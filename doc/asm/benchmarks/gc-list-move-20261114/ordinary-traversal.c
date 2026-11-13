/* Compare the exact old scan with the candidate on identical native/array/
 * closure graphs: callback order, refcounts, marks, list order and finalizers. */
#ifndef QJS_GC_SOURCE
#define QJS_GC_SOURCE "quickjs.c"
#endif
#include QJS_GC_SOURCE
#include "oracle.inc"
#if !defined(CONFIG_ASM_AARCH64)
int main(void){return 0;}
#else
static uint64_t checks;
#define CHECK(c) do{checks++;if(!(c)){fprintf(stderr,"batch check %d: %s\n",__LINE__,#c);abort();}}while(0)
typedef struct {uintptr_t pointer;unsigned id;} PtrID;
typedef struct {unsigned id;JSValue edge[4];} Payload;
static PtrID ids[32768];static unsigned id_count,phase,recording,used,freed[512];
static uint32_t records[2][1000000],*record;
static JSClassID graph_class;
static void put(uint32_t x){CHECK(used<countof(records[0]));record[used++]=x;}
static int compare_id(const void *a,const void *b){uintptr_t x=((const PtrID*)a)->pointer,y=((const PtrID*)b)->pointer;return (x>y)-(x<y);}
static unsigned id(void *p){PtrID key={(uintptr_t)p,0};PtrID *v=bsearch(&key,ids,id_count,sizeof(ids[0]),compare_id);CHECK(v);return v->id;}
static int gc_tag(int64_t tag){return tag==JS_TAG_OBJECT||tag==JS_TAG_FUNCTION_BYTECODE||tag==JS_TAG_MODULE;}
static void value_record(JSValue v){put((uint32_t)JS_VALUE_GET_TAG(v));if(gc_tag(JS_VALUE_GET_TAG(v))){put(id(JS_VALUE_GET_PTR(v)));put(js_rc(JS_VALUE_GET_PTR(v))->ref_count);}else{put(0);put(JS_VALUE_HAS_REF_COUNT(v)?js_rc(JS_VALUE_GET_PTR(v))->ref_count:0);}}
static void graph_mark(JSRuntime *rt,JSValueConst obj,JS_MarkFunc *mark){Payload *p=JS_GetOpaque(obj,graph_class);CHECK(p);if(recording){put(0x100);put(phase);put(p->id);put(js_rc(JS_VALUE_GET_PTR(obj))->ref_count);put(js_rc(JS_VALUE_GET_PTR(obj))->mark);}for(unsigned i=0;i<4;i++){if(recording){put(i);value_record(p->edge[i]);}JS_MarkValue(rt,p->edge[i],mark);if(recording)value_record(p->edge[i]);}}
static void graph_free(JSRuntime *rt,JSValue obj){Payload *p=JS_GetOpaque(obj,graph_class);CHECK(p&&p->id<countof(freed)&&freed[p->id]==0);freed[p->id]++;if(recording){put(0x200);put(phase);put(p->id);}for(unsigned i=0;i<4;i++)JS_FreeValueRT(rt,p->edge[i]);js_free_rt(rt,p);}
static void snapshot(struct list_head *head,unsigned label){struct list_head *el;put(0x300);put(label);unsigned n=0;list_for_each(el,head){JSGCObjectHeader *p=list_entry(el,JSGCObjectHeader,link);CHECK(el->next->prev==el&&el->prev->next==el);put(id(p));put(js_rc(p)->ref_count);put(js_rc(p)->mark);put(js_rc(p)->gc_obj_type);n++;}put(n);}
static void collect(JSRuntime *rt,int fast){phase=0;gc_remove_weak_objects(rt);phase=1;if(fast)gc_decref(rt);else oracle_decref(rt);snapshot(&rt->gc_obj_list,0);snapshot(&rt->tmp_obj_list,1);phase=2;if(fast)gc_scan(rt);else oracle_scan(rt);CHECK(list_empty(&rt->gc_zero_ref_count_list));snapshot(&rt->gc_obj_list,2);snapshot(&rt->tmp_obj_list,3);phase=3;if(fast)gc_free_cycles(rt);else oracle_gc_free_cycles(rt);snapshot(&rt->gc_obj_list,4);CHECK(list_empty(&rt->tmp_obj_list)&&list_empty(&rt->gc_zero_ref_count_list));}
static uint32_t random32(uint32_t *state){uint32_t x=*state;x^=x<<13;x^=x>>17;x^=x<<5;return *state=x;}
static JSValue eval(JSContext *ctx,const char *src){JSValue v=JS_Eval(ctx,src,strlen(src),"<batch-fixture>",JS_EVAL_TYPE_GLOBAL);CHECK(!JS_IsException(v));return v;}
static unsigned capture(unsigned n,unsigned topology,unsigned root_mode,uint32_t seed,int fast,unsigned which){JSRuntime *rt=JS_NewRuntime();CHECK(rt);JS_SetMaxStackSize(rt,8*1024*1024);JSClassDef cls={.class_name="GCGraphProbe",.finalizer=graph_free,.gc_mark=graph_mark};CHECK(JS_NewClass(rt,graph_class,&cls)==0);JSContext *ctx=JS_NewContext(rt);CHECK(ctx);JSValue nodes[512],roots[512];unsigned nr=0;memset(freed,0,sizeof(freed));recording=0;
 for(unsigned i=0;i<n;i++){nodes[i]=JS_NewObjectClass(ctx,graph_class);CHECK(!JS_IsException(nodes[i]));Payload *p=js_mallocz(ctx,sizeof(*p));CHECK(p);p->id=i;for(unsigned k=0;k<4;k++)p->edge[k]=JS_UNDEFINED;JS_SetOpaque(nodes[i],p);}
 JSValue factory=eval(ctx,"(function(x){return function(){return x;};})");
 for(unsigned i=0;i<n;i++){Payload *p=JS_GetOpaque(nodes[i],graph_class);unsigned target;
  if(topology==0)target=random32(&seed)%n;
  else if(topology==1){unsigned begin=(i/7)*7,end=begin+7;if(end>n)end=n;target=begin+random32(&seed)%(end-begin);}
  else if(topology==2)target=(i+1)%n;
  else if(topology==3)target=random32(&seed)%(i+1);
  else target=i;
  p->edge[0]=JS_DupValue(ctx,nodes[i]);p->edge[1]=JS_DupValue(ctx,nodes[target]);
  CHECK(JS_SetPropertyStr(ctx,nodes[i],"self",JS_DupValue(ctx,nodes[i]))>=0);
  CHECK(JS_SetPropertyStr(ctx,nodes[i],"next",JS_DupValue(ctx,nodes[target]))>=0);
  CHECK(JS_SetPropertyStr(ctx,nodes[i],"primitive",JS_NewInt32(ctx,i))>=0);
  CHECK(JS_SetPropertyStr(ctx,nodes[i],"deleted",JS_NewInt32(ctx,42))>=0);
  JSAtom deleted=JS_NewAtom(ctx,"deleted");CHECK(JS_DeleteProperty(ctx,nodes[i],deleted,0)==1);JS_FreeAtom(ctx,deleted);
  if(i%5==0){JSValue getter=JS_Call(ctx,factory,JS_UNDEFINED,1,&nodes[target]);CHECK(!JS_IsException(getter));JSAtom atom=JS_NewAtom(ctx,"accessor");CHECK(JS_DefinePropertyGetSet(ctx,nodes[i],atom,getter,JS_UNDEFINED,JS_PROP_CONFIGURABLE)>=0);JS_FreeAtom(ctx,atom);}

  if(i%3==0){JSValue a=JS_NewArray(ctx);CHECK(JS_SetPropertyUint32(ctx,a,0,JS_DupValue(ctx,nodes[target]))>=0);CHECK(JS_SetPropertyUint32(ctx,a,1,JS_NewInt32(ctx,i))>=0);p->edge[2]=a;}
  if(i%4==0){JSValue f=JS_Call(ctx,factory,JS_UNDEFINED,1,&nodes[target]);CHECK(!JS_IsException(f));p->edge[3]=f;}
  if(root_mode==1||(root_mode==2&&i%4==0)||(root_mode==3&&i==0))roots[nr++]=JS_DupValue(ctx,nodes[i]);
 }
 JS_FreeValue(ctx,factory);for(unsigned i=0;i<n;i++)JS_FreeValue(ctx,nodes[i]);
 id_count=0;struct list_head *el;list_for_each(el,&rt->gc_obj_list){CHECK(id_count<countof(ids));JSGCObjectHeader *p=list_entry(el,JSGCObjectHeader,link);ids[id_count]=(PtrID){(uintptr_t)p,id_count+1};id_count++;}qsort(ids,id_count,sizeof(ids[0]),compare_id);
 record=records[which];used=0;recording=1;collect(rt,fast);
 for(unsigned i=0;i<nr;i++)JS_FreeValue(ctx,roots[i]);collect(rt,fast);for(unsigned i=0;i<n;i++)CHECK(freed[i]==1);
 recording=0;JS_FreeContext(ctx);JS_FreeRuntime(rt);return used;
}

#ifdef CONFIG_GC_MOVE_TEST
struct MoveLists { struct list_head heads[2],nodes[16]; };
static int move_id(struct MoveLists *lists,struct list_head *p) {
 if(!p)return -1;
 for(int i=0;i<2;i++)if(p==&lists->heads[i])return 16+i;
 for(int i=0;i<16;i++)if(p==&lists->nodes[i])return i;
 abort();
}
static void move_tests(void) {
 unsigned cases=0;
 for(int source=1;source<=8;source++)for(int target=0;target<=8;target++)
 for(int position=0;position<source;position++)for(int same=0;same<2;same++) {
  struct MoveLists pair[2]={0};
  for(int k=0;k<2;k++) {
   init_list_head(&pair[k].heads[0]);init_list_head(&pair[k].heads[1]);
   for(int i=0;i<source;i++)list_add_tail(&pair[k].nodes[i],&pair[k].heads[0]);
   for(int i=0;i<target;i++)list_add_tail(&pair[k].nodes[8+i],&pair[k].heads[1]);
  }
  list_del(&pair[0].nodes[position]);list_add_tail(&pair[0].nodes[position],&pair[0].heads[!same]);
  gc_move_tail(&pair[1].nodes[position],&pair[1].heads[!same]);
  for(int i=0;i<18;i++) {
   struct list_head *a=i<16?&pair[0].nodes[i]:&pair[0].heads[i-16];
   struct list_head *b=i<16?&pair[1].nodes[i]:&pair[1].heads[i-16];
   CHECK(move_id(&pair[0],a->prev)==move_id(&pair[1],b->prev));
   CHECK(move_id(&pair[0],a->next)==move_id(&pair[1],b->next));
  }
  cases++;
 }
 printf("GC list move: %u permutations match original unlink/relink\n",cases);
}
#endif
int main(void){
#ifdef CONFIG_GC_MOVE_TEST
move_tests();
#endif
JS_NewClassID(&graph_class);unsigned cases=0;unsigned sizes[]={1,2,7,31,127};for(unsigned s=0;s<countof(sizes);s++)for(unsigned t=0;t<5;t++)for(unsigned roots=0;roots<4;roots++)for(unsigned k=1;k<=4;k++){uint32_t seed=UINT32_C(0x72635a1d)*k;unsigned a=capture(sizes[s],t,roots,seed,0,0),b=capture(sizes[s],t,roots,seed,1,1);if(a!=b||memcmp(records[0],records[1],a*sizeof(uint32_t))){fprintf(stderr,"trace mismatch size=%u topology=%u roots=%u seed=%u lengths=%u/%u\n",sizes[s],t,roots,k,a,b);unsigned m=a<b?a:b;for(unsigned i=0;i<m;i++)if(records[0][i]!=records[1][i]){fprintf(stderr,"first difference %u old=%u new=%u\n",i,records[0][i],records[1][i]);break;}abort();}cases++;}printf("GC traversal: %u differential graph cases; %llu checks; callback/refcount/mark/list/finalizer traces identical (active=%d)\n",cases,(unsigned long long)checks,QJS_ASM_GC_CHILDREN);return 0;}
#endif
