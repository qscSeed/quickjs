/* Actual primary/victim hits, cross-bytecode sharing and weak ownership. */
#define CONFIG_IC_TEST 1
#include "../quickjs.c"
static unsigned __maybe_unused checks;
#define CHECK(c) do { checks++; if (!(c)) { \
    fprintf(stderr,"megamorphic IC check %d: %s\n",__LINE__,#c); abort(); \
} } while (0)
#ifndef CONFIG_ASM_AARCH64
int main(void) { puts("megamorphic IC: native hit-path checks require AArch64"); return 0; }
#else
#include "ic-test-common.h"
static JSICFeedbackSlot *site(JSValue fn)
{
    JSFunctionBytecode *b=bytecode(fn);CHECK(js_ic_feedback(b)&&js_ic_feedback(b)->slot_count==1);return js_ic_feedback(b)->slots;
}
static JSICHandler guard(JSValue root,JSAtom atom)
{
    JSObject *o=JS_VALUE_GET_OBJ(root);
    JSICHandler h={.shape_id=o->shape->ic_shape_id,.key=atom,.class_id=o->class_id};return h;
}
static JSICHandler *find(JSRuntime *rt,JSICHandler h,BOOL store)
{
    if(!rt->ic_mega)return NULL;
    uint32_t hash=js_ic_mega_hash(&h);
    JSICHandler *p=&rt->ic_mega->primary[store][hash&((1U<<JS_IC_MEGA_PRIMARY_BITS)-1)];
    if(js_ic_handler_same_guard(p,&h))return p;
    p=&rt->ic_mega->secondary[store][js_ic_mega_secondary(hash,h.key)];
    return js_ic_handler_same_guard(p,&h)?p:NULL;
}
static JSValue object(JSContext *ctx,unsigned variant,int value)
{
    char key[32];snprintf(key,sizeof(key),"variant%u",variant);
    JSValue o=JS_NewObjectProto(ctx,JS_NULL);set(ctx,o,"value",value);set(ctx,o,"other",value+100);set(ctx,o,key,1);return o;
}
static void shared_hits(JSContext *ctx)
{
    js_ic_mega_free(ctx->rt);
    JSValue roots[8],a=eval(ctx,"(function(o){return o.value;})"),b=eval(ctx,"(function(o){return o.value;})");
    for(unsigned i=0;i<8;i++)roots[i]=object(ctx,i,10+i);
    get_is(ctx,a,roots[0],10);CHECK(handler(a)->kind==JS_IC_LOAD_FIELD);
    for(unsigned i=1;i<8;i++)get_is(ctx,a,roots[i],10+i);
    CHECK(site(a)->state==JS_IC_MEGAMORPHIC&&site(a)->count==0&&site(a)->polymorphic==NULL);
    for(unsigned i=3;i<8;i++)get_is(ctx,b,roots[i],10+i);
    CHECK(site(b)->state==JS_IC_MEGAMORPHIC);JSAtom atom=JS_NewAtom(ctx,"value");
    uint64_t misses=js_ic_test_named_misses[0];
    /* b never observed roots[0]; its hit must come from a's shared entry. */
    prove_hit(ctx,b,roots[0],JS_VALUE_GET_OBJ(roots[0]),atom,10);CHECK(js_ic_test_named_misses[0]==misses);
    JS_FreeValue(ctx,a);prove_hit(ctx,b,roots[1],JS_VALUE_GET_OBJ(roots[1]),atom,11);
    JSValue setter=eval(ctx,"(function(o,v){o.value=v;return v;})");
    for(unsigned i=0;i<5;i++) {JSValue args[]={roots[i],JS_NewInt32(ctx,30+i)};CHECK(number(ctx,JS_Call(ctx,setter,JS_UNDEFINED,2,args))==30+i);}
    CHECK(site(setter)->state==JS_IC_MEGAMORPHIC);
    JSObject *o=JS_VALUE_GET_OBJ(roots[0]);JSShape *shape=o->shape;uint64_t id=shape->ic_shape_id;
    uint32_t *bucket=&shape->hash_table[atom&shape->prop_hash_mask],saved=*bucket;CHECK(saved);
    misses=js_ic_test_named_misses[1];*bucket=0;JSValue args[]={roots[0],JS_NewInt32(ctx,77)};
    JSValue result=JS_Call(ctx,setter,JS_UNDEFINED,2,args);
    CHECK(o->shape==shape&&shape->ic_shape_id==id);*bucket=saved;CHECK(number(ctx,result)==77);
    CHECK(js_ic_test_named_misses[1]==misses);
    CHECK(find(ctx->rt,guard(roots[0],atom),FALSE)->kind==JS_IC_LOAD_FIELD);
    CHECK(find(ctx->rt,guard(roots[0],atom),TRUE)->kind==JS_IC_STORE_FIELD);
    prove_hit(ctx,b,roots[0],o,atom,77);
    /* Exercise the high half of actual non-reused IDs; never rewind it. */
    CHECK(ctx->rt->ic_shape_counter<UINT32_MAX);ctx->rt->ic_shape_counter=UINT32_MAX;
    for(unsigned i=0;i<3;i++) {
        JSValue high=object(ctx,10000+i,90+i);CHECK(JS_VALUE_GET_OBJ(high)->shape->ic_shape_id>UINT32_MAX);
        get_is(ctx,b,high,90+i);prove_hit(ctx,b,high,JS_VALUE_GET_OBJ(high),atom,90+i);JS_FreeValue(ctx,high);
    }
    JS_FreeValue(ctx,setter);JS_FreeValue(ctx,b);JS_FreeAtom(ctx,atom);
    for(unsigned i=0;i<8;i++)JS_FreeValue(ctx,roots[i]);
    js_ic_mega_free(ctx->rt);
}
static void key_collisions(JSContext *ctx)
{
    JSAtom keys[4096],a=JS_NewAtom(ctx,"megaLeft");unsigned count=0;JSAtom b=0;char key[48];
    do {snprintf(key,sizeof(key),"megaRight%u",count);keys[count++]=JS_NewAtom(ctx,key);
        if(keys[count-1]!=a&&((keys[count-1]^a)&((1U<<JS_IC_MEGA_PRIMARY_BITS)-1))==0)b=keys[count-1];
    } while(!b&&count<countof(keys));CHECK(b);
    char source[160];snprintf(source,sizeof(source),"(function(o){return o.%s;})",key);
    JSValue left=eval(ctx,"(function(o){return o.megaLeft;})"),right=eval(ctx,source),roots[5];
    for(unsigned i=0;i<5;i++) {
        roots[i]=object(ctx,i,0);CHECK(JS_SetProperty(ctx,roots[i],a,JS_NewInt32(ctx,11))==1);
        CHECK(JS_SetProperty(ctx,roots[i],b,JS_NewInt32(ctx,22))==1);get_is(ctx,left,roots[i],11);
    }
    for(unsigned i=0;i<5;i++)get_is(ctx,right,roots[i],22);
    CHECK(site(left)->state==JS_IC_MEGAMORPHIC&&site(right)->state==JS_IC_MEGAMORPHIC);
    JSICHandler h=guard(roots[0],a);uint32_t hash=js_ic_mega_hash(&h);
    CHECK(ctx->rt->ic_mega->primary[0][hash&((1U<<JS_IC_MEGA_PRIMARY_BITS)-1)].key==b);
    CHECK(find(ctx->rt,h,FALSE));prove_hit(ctx,left,roots[0],JS_VALUE_GET_OBJ(roots[0]),a,11);
    prove_hit(ctx,right,roots[0],JS_VALUE_GET_OBJ(roots[0]),b,22);
    for(unsigned i=0;i<5;i++)JS_FreeValue(ctx,roots[i]);JS_FreeValue(ctx,left);JS_FreeValue(ctx,right);
    js_ic_mega_free(ctx->rt);JS_FreeAtom(ctx,a);for(unsigned i=0;i<count;i++)JS_FreeAtom(ctx,keys[i]);
}
static unsigned class_traps;
static JSValue class_get(JSContext *ctx,JSValueConst object,JSAtom atom,JSValueConst receiver)
{ class_traps++;return JS_NewInt32(ctx,999); }
static JSClassExoticMethods class_exotic={.get_property=class_get};
static void class_collision(JSContext *ctx)
{
    JSValue roots[5],fn=eval(ctx,"(function(o){return o.value;})");
    for(unsigned i=0;i<5;i++) {roots[i]=object(ctx,i,10+i);get_is(ctx,fn,roots[i],10+i);}
    JSClassID id=0;do {id=0;JS_NewClassID(&id);}while((id&31)!=JS_CLASS_OBJECT);
    JSClassDef definition={.class_name="MegaClass",.exotic=&class_exotic};CHECK(JS_NewClass(ctx->rt,id,&definition)==0);
    JSValue other=JS_NewObjectProtoClass(ctx,JS_NULL,id);set(ctx,other,"value",44);set(ctx,other,"other",144);set(ctx,other,"variant0",1);
    CHECK(JS_VALUE_GET_OBJ(other)->shape==JS_VALUE_GET_OBJ(roots[0])->shape);
    JSAtom atom=JS_NewAtom(ctx,"value");uint64_t misses=js_ic_test_named_misses[0];get_is(ctx,fn,other,44);
    /* A class collision is harmless for the same physical own data layout. */
    CHECK(js_ic_test_named_misses[0]==misses);CHECK(class_traps==0);
    prove_hit(ctx,fn,roots[0],JS_VALUE_GET_OBJ(roots[0]),atom,10);prove_hit(ctx,fn,other,JS_VALUE_GET_OBJ(other),atom,44);
    /* Missing/prototype handlers still need class validation at this same
     * shared-table collision. Promote the actual plain entry to the primary
     * bucket, then verify that it cannot suppress the exotic get hook. */
    JSValue missing=eval(ctx,"(function(o){return o.absent;})");
    JSAtom absent=JS_NewAtom(ctx,"absent");
    for(unsigned i=0;i<5;i++)get_missing(ctx,missing,roots[i]);
    CHECK(site(missing)->state==JS_IC_MEGAMORPHIC);
    JSICHandler plain=guard(roots[0],absent),custom=guard(other,absent);
    uint32_t mask=(1U<<JS_IC_MEGA_PRIMARY_BITS)-1;
    CHECK((js_ic_mega_hash(&plain)&mask)==(js_ic_mega_hash(&custom)&mask));
    JSICHandler *h=find(ctx->rt,plain,FALSE);CHECK(h&&h->kind==JS_IC_LOAD_MISSING);
    js_ic_mega_record(ctx->rt,h,FALSE);
    CHECK(ctx->rt->ic_mega->primary[0][js_ic_mega_hash(&plain)&mask].class_id==JS_CLASS_OBJECT);
    get_is(ctx,missing,other,999);CHECK(class_traps==1);
    JS_FreeValue(ctx,missing);JS_FreeAtom(ctx,absent);
    JS_FreeAtom(ctx,atom);JS_FreeValue(ctx,other);JS_FreeValue(ctx,fn);for(unsigned i=0;i<5;i++)JS_FreeValue(ctx,roots[i]);js_ic_mega_free(ctx->rt);
}
static void weak_eviction(JSContext *ctx)
{
    JSRuntime *rt=ctx->rt;rt->ic_mega=js_mallocz_rt(rt,sizeof(*rt->ic_mega));CHECK(rt->ic_mega);
    JSAtom key=JS_NewAtom(ctx,"mega-eviction-key");JSValue proto=JS_NewObjectProto(ctx,JS_NULL);set(ctx,proto,"evictionUnique",9);
    CHECK(js_shape_prepare_update(ctx,JS_VALUE_GET_OBJ(proto),NULL)==0);JSValue root=JS_NewObjectProto(ctx,proto);
    JSICValidityCell *cell=js_ic_cell_new(rt,JS_VALUE_GET_OBJ(root),JS_VALUE_GET_OBJ(proto),1,FALSE);CHECK(cell);
    JSICHandler a={.shape_id=UINT64_C(1)<<40,.key=key,.class_id=JS_CLASS_OBJECT,.kind=JS_IC_LOAD_PROTO_FIELD,.validity=cell};
    uint32_t hash=js_ic_mega_hash(&a),primary=hash&((1U<<JS_IC_MEGA_PRIMARY_BITS)-1),secondary=js_ic_mega_secondary(hash,key);
    js_ic_mega_record(rt,&a,FALSE);js_ic_cell_release(rt,cell);CHECK(cell->ref_count==1);
    JSICHandler b=a;b.shape_id+=1U<<20;b.validity=NULL;b.kind=JS_IC_LOAD_FIELD;
    CHECK((js_ic_mega_hash(&b)&((1U<<JS_IC_MEGA_PRIMARY_BITS)-1))==primary);
    CHECK(js_ic_mega_secondary(js_ic_mega_hash(&b),key)==secondary);
    js_ic_mega_record(rt,&b,FALSE);CHECK(rt->ic_mega->secondary[0][secondary].validity==cell&&cell->ref_count==1);
    /* A source residing in the victim slot survives promotion/overwriting. */
    js_ic_mega_record(rt,&rt->ic_mega->secondary[0][secondary],FALSE);
    CHECK(rt->ic_mega->primary[0][primary].validity==cell&&cell->ref_count==1);
    js_ic_mega_record(rt,&rt->ic_mega->primary[0][primary],FALSE);CHECK(cell->ref_count==1);
    js_ic_mega_record(rt,&b,FALSE);JSICHandler c=b;c.shape_id+=1U<<20;
    js_ic_mega_record(rt,&c,FALSE);CHECK(!JS_VALUE_GET_OBJ(proto)->shape->ic_dependencies);
    CHECK(!find(rt,a,FALSE));CHECK(find(rt,b,FALSE)&&find(rt,c,FALSE));
    js_ic_mega_free(rt);JS_FreeAtom(ctx,key);JS_FreeValue(ctx,root);JS_FreeValue(ctx,proto);
}
static JSValue purge(JSContext *ctx,JSValueConst this_val,int argc,JSValueConst *argv)
{ js_ic_mega_free(ctx->rt);JS_RunGC(ctx->rt);return JS_UNDEFINED; }
static void prototype_lifetimes(JSContext *ctx)
{
    JSValue roots[5],protos[5],fn=eval(ctx,"(function(o){return o.value;})");JSAtom atom=JS_NewAtom(ctx,"value");
    for(unsigned i=0;i<5;i++) {protos[i]=object(ctx,100+i,41+i);CHECK(js_shape_prepare_update(ctx,JS_VALUE_GET_OBJ(protos[i]),NULL)==0);
        roots[i]=JS_NewObjectProto(ctx,protos[i]);get_is(ctx,fn,roots[i],41+i);}
    CHECK(site(fn)->state==JS_IC_MEGAMORPHIC);JSICHandler query=guard(roots[0],atom);JSICHandler *h=find(ctx->rt,query,FALSE);
    CHECK(h&&h->kind==JS_IC_LOAD_PROTO_FIELD&&h->validity->ref_count==1);JSICValidityCell *cell=h->validity;
    prove_hit(ctx,fn,roots[0],JS_VALUE_GET_OBJ(protos[0]),atom,41);set(ctx,protos[0],"value",71);
    CHECK(cell->valid);prove_hit(ctx,fn,roots[0],JS_VALUE_GET_OBJ(protos[0]),atom,71);
    CHECK(JS_DeleteProperty(ctx,protos[0],atom,JS_PROP_THROW)==1);CHECK(!cell->valid);get_missing(ctx,fn,roots[0]);
    h=find(ctx->rt,query,FALSE);CHECK(h&&h->kind==JS_IC_LOAD_MISSING);
    set(ctx,protos[0],"value",81);get_is(ctx,fn,roots[0],81);h=find(ctx->rt,query,FALSE);CHECK(h&&h->kind==JS_IC_LOAD_PROTO_FIELD);
    cell=h->validity;JS_FreeValue(ctx,fn);CHECK(cell->valid&&cell->ref_count==1);
    JS_FreeValue(ctx,roots[0]);JS_FreeValue(ctx,protos[0]);CHECK(!cell->valid);
    for(uint32_t i=0;i<cell->dependency_count;i++)CHECK(!cell->dependencies[i].shape);
    for(unsigned i=1;i<5;i++){JS_FreeValue(ctx,roots[i]);JS_FreeValue(ctx,protos[i]);}
    JS_RunGC(ctx->rt);js_ic_mega_free(ctx->rt);
    JSValue global=JS_GetGlobalObject(ctx);CHECK(JS_SetPropertyStr(ctx,global,"purgeMega",JS_NewCFunction(ctx,purge,"purgeMega",0))==1);JS_FreeValue(ctx,global);
    fn=eval(ctx,"(function(o){return o.value;})");
    for(unsigned i=0;i<5;i++) {
        char source[200];snprintf(source,sizeof(source),"({get value(){if(this.erase)purgeMega();return this.offset;},unique%u:1})",i);
        protos[i]=eval(ctx,source);roots[i]=JS_NewObjectProto(ctx,protos[i]);set(ctx,roots[i],"erase",0);set(ctx,roots[i],"offset",92+i);get_is(ctx,fn,roots[i],92+i);
    }
    CHECK(site(fn)->state==JS_IC_MEGAMORPHIC);set(ctx,roots[0],"erase",1);
    prove_hit(ctx,fn,roots[0],JS_VALUE_GET_OBJ(protos[0]),atom,92);CHECK(!ctx->rt->ic_mega);
    JS_FreeValue(ctx,fn);for(unsigned i=0;i<5;i++){JS_FreeValue(ctx,roots[i]);JS_FreeValue(ctx,protos[i]);}JS_FreeAtom(ctx,atom);
}
static void allocation_failure(JSContext *ctx)
{
    JSRuntime *rt=ctx->rt;JSValue roots[5],fn=eval(ctx,"(function(o){return o.value;})");
    for(unsigned i=0;i<5;i++)roots[i]=object(ctx,i,10+i);
    for(unsigned i=0;i<4;i++)get_is(ctx,fn,roots[i],10+i);
    CHECK(!rt->ic_mega&&site(fn)->state==JS_IC_POLYMORPHIC);
    JSICHandler h=guard(roots[4],JS_ATOM_value);h.kind=JS_IC_LOAD_FIELD;
    JS_ThrowTypeError(ctx,"mega allocation keeps pending exception");size_t limit=rt->malloc_ctx.malloc_state.malloc_limit;JS_SetMemoryLimit(rt,0);
    js_ic_feedback_record(rt,site(fn),&h);JS_SetMemoryLimit(rt,limit);
    CHECK(site(fn)->state==JS_IC_GENERIC&&!rt->ic_mega);
    JSValue e=JS_GetException(ctx);const char *text=JS_ToCString(ctx,e);CHECK(text&&strstr(text,"mega allocation keeps pending exception"));JS_FreeCString(ctx,text);JS_FreeValue(ctx,e);
    uint64_t misses=js_ic_test_named_misses[0];get_is(ctx,fn,roots[4],14);get_is(ctx,fn,roots[4],14);CHECK(js_ic_test_named_misses[0]==misses);
    JS_FreeValue(ctx,fn);for(unsigned i=0;i<5;i++)JS_FreeValue(ctx,roots[i]);
}
static void memory_and_shutdown(JSContext *ctx)
{
    JSRuntime *rt=ctx->rt;CHECK(!rt->ic_mega);
    JSValue proto=JS_NewObjectProto(ctx,JS_NULL);set(ctx,proto,"memoryUnique",9);
    CHECK(js_shape_prepare_update(ctx,JS_VALUE_GET_OBJ(proto),NULL)==0);JSValue root=JS_NewObjectProto(ctx,proto);
    JSAtom atom=JS_NewAtom(ctx,"mega-memory-key");JSMemoryUsage before,after;JS_ComputeMemoryUsage(rt,&before);
    rt->ic_mega=js_mallocz_rt(rt,sizeof(*rt->ic_mega));CHECK(rt->ic_mega);
    JSICValidityCell *cell=js_ic_cell_new(rt,JS_VALUE_GET_OBJ(root),JS_VALUE_GET_OBJ(proto),1,FALSE);CHECK(cell);
    JSICHandler h=guard(root,atom);h.kind=JS_IC_LOAD_PROTO_FIELD;h.validity=cell;
    js_ic_mega_record(rt,&h,FALSE);js_ic_cell_release(rt,cell);JS_ComputeMemoryUsage(rt,&after);
    CHECK(after.memory_used_size-before.memory_used_size==(int64_t)(sizeof(*rt->ic_mega)+sizeof(*cell)+sizeof(JSICDependency)));
    CHECK(after.memory_used_count-before.memory_used_count==2);CHECK(after.js_func_size==before.js_func_size);
    JSRuntime *other=JS_NewRuntime();CHECK(other&&!other->ic_mega);CHECK(!find(other,h,FALSE));JS_FreeRuntime(other);
    js_ic_mega_free(rt);JS_ComputeMemoryUsage(rt,&after);CHECK(after.memory_used_size==before.memory_used_size);
    CHECK(after.memory_used_count==before.memory_used_count);
    /* Leave owned keys/bookkeeping for the real JS_FreeRuntime teardown. */
    rt->ic_mega=js_mallocz_rt(rt,sizeof(*rt->ic_mega));CHECK(rt->ic_mega);
    cell=js_ic_cell_new(rt,JS_VALUE_GET_OBJ(root),JS_VALUE_GET_OBJ(proto),1,FALSE);CHECK(cell);h.validity=cell;
    js_ic_mega_record(rt,&h,FALSE);js_ic_cell_release(rt,cell);JS_FreeAtom(ctx,atom);
    JS_FreeValue(ctx,root);JS_FreeValue(ctx,proto);CHECK(!cell->valid&&cell->ref_count==1);
}

int main(void)
{
    JSRuntime *rt=JS_NewRuntime();CHECK(rt);JS_SetMaxStackSize(rt,8*1024*1024);JSContext *ctx=JS_NewContext(rt);CHECK(ctx);
    fprintf(stderr,"mega: shared hits\n");shared_hits(ctx);
    fprintf(stderr,"mega: key collisions\n");key_collisions(ctx);
    fprintf(stderr,"mega: class collisions\n");class_collision(ctx);
    fprintf(stderr,"mega: eviction\n");weak_eviction(ctx);
    fprintf(stderr,"mega: weak lifetimes\n");prototype_lifetimes(ctx);
    fprintf(stderr,"mega: optional OOM\n");allocation_failure(ctx);
    fprintf(stderr,"mega: memory/shutdown\n");memory_and_shutdown(ctx);
    JS_FreeContext(ctx);JS_FreeRuntime(rt);printf("megamorphic IC: %u checks passed; shared primary/victim hits, namespaces and weak lifecycle\n",checks);return 0;
}
#endif
