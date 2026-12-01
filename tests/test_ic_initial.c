/* Initial layout identity is shared only for the same live prototype object.
 * Exercise real constructors, private initialization, weak death/address reuse,
 * collisions, mutations and actual generated hits without pinning any object. */
#define CONFIG_IC_TEST 1
#include "../quickjs.c"
static unsigned checks, finalized;
static JSClassID probe_class;
static BOOL expect_disabled, require_reuse = TRUE;
#define CHECK(c) do { checks++; if (!(c)) { \
 fprintf(stderr,"initial layout check %d: %s\n",__LINE__,#c);abort(); \
} } while(0)
static JSICInitialEntry *entry(JSRuntime *rt,JSObject *proto)
{
    JSICInitialCache *cache=rt->ic_initial;
    if(!cache||cache==&js_ic_disabled_initial)return NULL;
    JSICInitialEntry *e=cache->entries[js_ic_initial_hash(proto)];
    for(unsigned i=0;i<JS_IC_INITIAL_WAYS;i++)if(e[i].identity&&e[i].proto==proto)return e+i;
    return NULL;
}
static void finalizer(JSRuntime *rt,JSValue value)
{
    finalized++;CHECK(!entry(rt,JS_VALUE_GET_OBJ(value)));
    if(expect_disabled)CHECK(rt->ic_initial==&js_ic_disabled_initial);
}
static void register_class(JSRuntime *rt)
{
    if(!probe_class)JS_NewClassID(&probe_class);
    JSClassDef def={.class_name="InitialLayoutProbe",.finalizer=finalizer};
    CHECK(JS_NewClass(rt,probe_class,&def)==0);
}
static uint64_t id(JSValue object){return JS_VALUE_GET_OBJ(object)->shape->ic_shape_id;}
static void set(JSContext *ctx,JSValue object,const char *key,int n)
{CHECK(JS_SetPropertyStr(ctx,object,key,JS_NewInt32(ctx,n))==1);}
static JSValue eval(JSContext *ctx,const char *source)
{
    JSValue v=JS_Eval(ctx,source,strlen(source),"<initial-layout>",JS_EVAL_TYPE_GLOBAL);
    CHECK(!JS_IsException(v));return v;
}
static JSValue invoke(JSContext *ctx,JSValue fn,JSValue root)
{
    JSValue v=JS_Call(ctx,fn,JS_UNDEFINED,1,&root);CHECK(!JS_IsException(v));return v;
}
static void get_is(JSContext *ctx,JSValue fn,JSValue root,int n)
{
    JSValue v=invoke(ctx,fn,root);int actual;CHECK(JS_ToInt32(ctx,&actual,v)==0&&actual==n);JS_FreeValue(ctx,v);
}
#ifdef CONFIG_ASM_AARCH64
static JSICFeedbackSlot *site(JSValue fn)
{
    JSFunctionBytecode *b=JS_VALUE_GET_OBJ(fn)->u.func.function_bytecode;
    CHECK(js_ic_feedback(b)&&js_ic_feedback(b)->slot_count==1);return js_ic_feedback(b)->slots;
}
static void prove(JSContext *ctx,JSValue fn,JSValue root,JSObject *holder,JSAtom atom,int n)
{
    uint32_t *bucket=&holder->shape->hash_table[atom&holder->shape->prop_hash_mask],saved=*bucket;
    CHECK(saved);uint64_t misses=js_ic_test_named_misses[0];*bucket=0;
    JSValue v=invoke(ctx,fn,root);*bucket=saved;
    int actual;CHECK(JS_ToInt32(ctx,&actual,v)==0&&actual==n);JS_FreeValue(ctx,v);
    CHECK(js_ic_test_named_misses[0]==misses);
}
#endif
static void repeated_empty(JSContext *ctx)
{
    JSValue proto=JS_NewObjectProto(ctx,JS_NULL);set(ctx,proto,"value",41);
    JSValue fn=eval(ctx,"(function(o){return o.value;})");JSAtom atom=JS_NewAtom(ctx,"value");
    uint64_t initial=0;
#ifdef CONFIG_ASM_AARCH64
    uint64_t misses=js_ic_test_named_misses[0];
#endif
    for(unsigned i=0;i<128;i++) {
        JSValue root=JS_NewObjectProto(ctx,proto);CHECK(!JS_IsException(root));
        CHECK(JS_VALUE_GET_OBJ(root)->shape->prop_count==0);
        if(!i)initial=id(root);CHECK(initial&&id(root)==initial);
        get_is(ctx,fn,root,41);
#ifdef CONFIG_ASM_AARCH64
        CHECK(site(fn)->state==JS_IC_MONOMORPHIC);
        CHECK(site(fn)->monomorphic.shape_id==initial);
        CHECK(js_ic_test_named_misses[0]==misses+1);
        prove(ctx,fn,root,JS_VALUE_GET_OBJ(proto),atom,41);
#endif
        set(ctx,root,"added",1);CHECK(id(root)!=initial);JS_FreeValue(ctx,root);
    }
    JSValue root=JS_NewObjectProto(ctx,proto);CHECK(id(root)==initial);
    set(ctx,root,"value",99);CHECK(id(root)!=initial);get_is(ctx,fn,root,99);
    JS_FreeValue(ctx,root);
    set(ctx,proto,"value",42);root=JS_NewObjectProto(ctx,proto);CHECK(id(root)==initial);get_is(ctx,fn,root,42);
    CHECK(JS_DeleteProperty(ctx,proto,atom,JS_PROP_THROW)==1);
    JSValue v=invoke(ctx,fn,root);CHECK(JS_IsUndefined(v));JS_FreeValue(ctx,v);
    set(ctx,proto,"value",43);get_is(ctx,fn,root,43);
#ifdef CONFIG_ASM_AARCH64
    prove(ctx,fn,root,JS_VALUE_GET_OBJ(proto),atom,43);
#endif
    JS_FreeValue(ctx,root);JS_FreeAtom(ctx,atom);JS_FreeValue(ctx,fn);JS_FreeValue(ctx,proto);
}
static void real_constructors(JSContext *ctx)
{
    JSValue bundle=eval(ctx,"(function(){var sum=0,Cs=[];function make(tag){"
        "function C(){this.initialize();this.extra=1;}"
        "C.prototype={initialize:function(){sum+=tag;}};return C;}"
        "for(var i=0;i<8;i++)Cs.push(make(i+1));"
        "return {ctors:Cs,run:function(n){for(var j=0;j<n;j++)new Cs[j&7]();return sum;}};})()");
    JSValue ctors=JS_GetPropertyStr(ctx,bundle,"ctors"),run=JS_GetPropertyStr(ctx,bundle,"run");
    JSValue a=JS_GetPropertyUint32(ctx,ctors,0),b=JS_GetPropertyUint32(ctx,ctors,1);
    CHECK(JS_VALUE_GET_OBJ(a)->u.func.function_bytecode==JS_VALUE_GET_OBJ(b)->u.func.function_bytecode);
    JSValue n=JS_NewInt32(ctx,8),v=JS_Call(ctx,run,JS_UNDEFINED,1,&n);
    CHECK(!JS_IsException(v)&&JS_VALUE_GET_INT(v)==36);JS_FreeValue(ctx,v);
#ifdef CONFIG_ASM_AARCH64
    JSFunctionBytecode *code=JS_VALUE_GET_OBJ(a)->u.func.function_bytecode;CHECK(js_ic_feedback(code));
    JSICFeedbackSlot *load=NULL;
    for(unsigned i=0;i<js_ic_feedback(code)->slot_count;i++)if(js_ic_feedback(code)->slots[i].kind==JS_IC_LOAD_NAMED)load=&js_ic_feedback(code)->slots[i];
    CHECK(load&&load->state==JS_IC_MEGAMORPHIC);
    uint32_t *buckets[8],saved[8];unsigned count=0;JSAtom atom=JS_NewAtom(ctx,"initialize");
    for(unsigned i=0;i<8;i++) {
        JSValue ctor=JS_GetPropertyUint32(ctx,ctors,i),proto=JS_GetPropertyStr(ctx,ctor,"prototype");
        JSShape *shape=JS_VALUE_GET_OBJ(proto)->shape;uint32_t *bucket=&shape->hash_table[atom&shape->prop_hash_mask];
        unsigned j;for(j=0;j<count;j++)if(buckets[j]==bucket)break;
        if(j==count){CHECK(*bucket);buckets[count]=bucket;saved[count++]=*bucket;}
        JS_FreeValue(ctx,proto);JS_FreeValue(ctx,ctor);
    }
    uint64_t misses=js_ic_test_named_misses[0];
    for(unsigned i=0;i<count;i++)*buckets[i]=0;
#endif
    n=JS_NewInt32(ctx,256);v=JS_Call(ctx,run,JS_UNDEFINED,1,&n);
#ifdef CONFIG_ASM_AARCH64
    for(unsigned i=0;i<count;i++)*buckets[i]=saved[i];
    CHECK(js_ic_test_named_misses[0]==misses);JS_FreeAtom(ctx,atom);
#endif
    CHECK(!JS_IsException(v)&&JS_VALUE_GET_INT(v)==1188);JS_FreeValue(ctx,v);
    JS_FreeValue(ctx,a);JS_FreeValue(ctx,b);JS_FreeValue(ctx,ctors);JS_FreeValue(ctx,run);JS_FreeValue(ctx,bundle);
}
static void distinct_and_private(JSContext *ctx)
{
    JSValue a=JS_NewObject(ctx),b=JS_NewObject(ctx);set(ctx,a,"value",11);set(ctx,b,"value",22);
    CHECK(JS_VALUE_GET_OBJ(a)->shape==JS_VALUE_GET_OBJ(b)->shape);
    JSValue x=JS_NewObjectProto(ctx,a),y=JS_NewObjectProto(ctx,b);
    CHECK(id(x)&&id(y)&&id(x)!=id(y));
    JSValue fn=eval(ctx,"(function(o){return o.value;})");get_is(ctx,fn,x,11);get_is(ctx,fn,y,22);
#ifdef CONFIG_ASM_AARCH64
    JSAtom key=JS_NewAtom(ctx,"value");prove(ctx,fn,x,JS_VALUE_GET_OBJ(a),key,11);
    prove(ctx,fn,y,JS_VALUE_GET_OBJ(b),key,22);JS_FreeAtom(ctx,key);
#endif
    JSValue p=JS_NewObjectProtoClassAlloc(ctx,a,JS_CLASS_OBJECT,4);
    JSValue q=JS_NewObjectProtoClassAlloc(ctx,a,JS_CLASS_OBJECT,4);
    CHECK(id(p)!=id(q)&&id(p)!=id(x)&&id(q)!=id(x));
    CHECK(!JS_VALUE_GET_OBJ(p)->shape->is_hashed);
    uint64_t old=id(x);CHECK(JS_SetPrototype(ctx,x,b)==1);CHECK(id(x)!=old);get_is(ctx,fn,x,22);
    JS_FreeValue(ctx,p);JS_FreeValue(ctx,q);JS_FreeValue(ctx,fn);
    JS_FreeValue(ctx,x);JS_FreeValue(ctx,y);JS_FreeValue(ctx,a);JS_FreeValue(ctx,b);
}
static JSObject *expected_receiver;
static JSValue getter(JSContext *ctx,JSValueConst this_val,int argc,JSValueConst *argv)
{ CHECK(JS_VALUE_GET_OBJ(this_val)==expected_receiver);return JS_NewInt32(ctx,71); }
static JSValue replacement(JSContext *ctx,JSValueConst this_val,int argc,JSValueConst *argv)
{ CHECK(JS_VALUE_GET_OBJ(this_val)==expected_receiver);return JS_NewInt32(ctx,72); }
static void getters_missing(JSContext *ctx)
{
    JSValue proto=JS_NewObjectProto(ctx,JS_NULL);JSAtom key=JS_NewAtom(ctx,"value");
    CHECK(JS_DefinePropertyGetSet(ctx,proto,key,JS_NewCFunction(ctx,getter,"get",0),JS_UNDEFINED,JS_PROP_CONFIGURABLE)==1);
    JSValue fn=eval(ctx,"(function(o){return o.value;})");uint64_t initial=0;
#ifdef CONFIG_ASM_AARCH64
    uint64_t misses=js_ic_test_named_misses[0];
#endif
    for(unsigned i=0;i<32;i++) {
        JSValue root=JS_NewObjectProto(ctx,proto);if(!i)initial=id(root);CHECK(id(root)==initial);
        expected_receiver=JS_VALUE_GET_OBJ(root);get_is(ctx,fn,root,71);
#ifdef CONFIG_ASM_AARCH64
        CHECK(js_ic_test_named_misses[0]==misses+1);prove(ctx,fn,root,JS_VALUE_GET_OBJ(proto),key,71);
#endif
        set(ctx,root,"added",1);JS_FreeValue(ctx,root);
    }
    CHECK(JS_DefinePropertyGetSet(ctx,proto,key,JS_NewCFunction(ctx,replacement,"get2",0),JS_UNDEFINED,JS_PROP_CONFIGURABLE)==1);
    JSValue root=JS_NewObjectProto(ctx,proto);CHECK(id(root)==initial);expected_receiver=JS_VALUE_GET_OBJ(root);
    get_is(ctx,fn,root,72);JS_FreeValue(ctx,root);
    CHECK(JS_DeleteProperty(ctx,proto,key,JS_PROP_THROW)==1);
    for(unsigned i=0;i<32;i++) {
        root=JS_NewObjectProto(ctx,proto);CHECK(id(root)==initial);
        JSValue v=invoke(ctx,fn,root);CHECK(JS_IsUndefined(v));JS_FreeValue(ctx,v);
#ifdef CONFIG_ASM_AARCH64
        CHECK(site(fn)->monomorphic.kind==JS_IC_LOAD_MISSING);
#endif
        set(ctx,root,"added",1);JS_FreeValue(ctx,root);
    }
    JS_FreeAtom(ctx,key);JS_FreeValue(ctx,fn);JS_FreeValue(ctx,proto);
}
static void header_flags(JSContext *ctx)
{
    JSValue proto=JS_NewObjectProto(ctx,JS_NULL),root=JS_NewObjectProto(ctx,proto);
    CHECK(JS_VALUE_GET_OBJ(proto)->ic_initial_key);
    JSValue fn=eval(ctx,"(function(o){return (o?1:0)+(typeof o==='object'?2:0)+(o==null?8:0);})");
    get_is(ctx,fn,proto,3);JS_SetIsHTMLDDA(ctx,proto);get_is(ctx,fn,proto,8);
    CHECK(JS_VALUE_GET_OBJ(proto)->ic_initial_key&&JS_VALUE_GET_OBJ(proto)->is_HTMLDDA);
    JS_FreeValue(ctx,root);JS_FreeValue(ctx,proto);JS_FreeValue(ctx,fn);
}
static void weak_death(JSContext *ctx)
{
    JSValue fn=eval(ctx,"(function(o){return o.value;})");
    JSValue proto=JS_NewObjectProtoClass(ctx,JS_NULL,probe_class);set(ctx,proto,"value",31);
    JSValue root=JS_NewObjectProto(ctx,proto);get_is(ctx,fn,root,31);
    uintptr_t old_address=(uintptr_t)JS_VALUE_GET_OBJ(proto);uint64_t old_id=id(root);
    CHECK(entry(ctx->rt,JS_VALUE_GET_OBJ(proto)));
    unsigned before=finalized;JS_FreeValue(ctx,root);JS_FreeValue(ctx,proto);CHECK(finalized==before+1);
    CHECK(!entry(ctx->rt,(JSObject *)old_address));
    BOOL reused=FALSE;
    for(unsigned i=0;i<1024&&!reused;i++) {
        proto=JS_NewObjectProtoClass(ctx,JS_NULL,probe_class);set(ctx,proto,"value",32);
        root=JS_NewObjectProto(ctx,proto);CHECK(id(root)!=old_id);get_is(ctx,fn,root,32);
        reused=(uintptr_t)JS_VALUE_GET_OBJ(proto)==old_address;
        JS_FreeValue(ctx,root);JS_FreeValue(ctx,proto);
    }
    CHECK(reused||!require_reuse);
    proto=JS_NewObjectProtoClass(ctx,JS_NULL,probe_class);set(ctx,proto,"value",33);
    CHECK(JS_SetPropertyStr(ctx,proto,"self",JS_DupValue(ctx,proto))==1);
    root=JS_NewObjectProto(ctx,proto);get_is(ctx,fn,root,33);
    before=finalized;JS_FreeValue(ctx,root);JS_FreeValue(ctx,proto);JS_RunGC(ctx->rt);CHECK(finalized==before+1);
    JS_FreeValue(ctx,fn);
}
static void collisions(JSContext *ctx)
{
    JSValue pool[1024];unsigned count=0,selected[JS_IC_INITIAL_WAYS+1],n=0,bucket=0;
    while(count<countof(pool)&&n<countof(selected)) {
        pool[count]=JS_NewObjectProto(ctx,JS_NULL);CHECK(!JS_IsException(pool[count]));
        uint32_t hash=js_ic_initial_hash(JS_VALUE_GET_OBJ(pool[count]));if(!count)bucket=hash;
        if(hash==bucket)selected[n++]=count;
        count++;
    }
    CHECK(n==countof(selected));
    for(unsigned i=0;i<n;i++)set(ctx,pool[selected[i]],"value",100+i);
    js_ic_initial_free(ctx->rt);ctx->rt->ic_initial=NULL;
    uint64_t first=0;
    for(unsigned i=0;i<n;i++) {
        JSValue root=JS_NewObjectProto(ctx,pool[selected[i]]);if(!i)first=id(root);
        CHECK(id(root));set(ctx,root,"added",1);JS_FreeValue(ctx,root);
    }
    CHECK(!entry(ctx->rt,JS_VALUE_GET_OBJ(pool[selected[0]])));
    JSValue root=JS_NewObjectProto(ctx,pool[selected[0]]);CHECK(id(root)!=first);
    JSValue value=JS_GetPropertyStr(ctx,root,"value");CHECK(JS_VALUE_GET_INT(value)==100);JS_FreeValue(ctx,value);
    JS_FreeValue(ctx,root);for(unsigned i=0;i<count;i++)JS_FreeValue(ctx,pool[i]);
}
static void memory_and_oom(JSContext *ctx)
{
    JSRuntime *rt=ctx->rt;JSValue proto=JS_NewObjectProto(ctx,JS_NULL);
    js_ic_initial_free(rt);rt->ic_initial=NULL;
    CHECK(js_ic_initial_identity(rt,JS_VALUE_GET_OBJ(proto),js_ic_new_shape_id(rt))!=0);
    JSMemoryUsage a,b;JS_ComputeMemoryUsage(rt,&a);js_ic_initial_free(rt);JS_ComputeMemoryUsage(rt,&b);
    CHECK(a.memory_used_size-b.memory_used_size==sizeof(JSICInitialCache));
    CHECK(a.memory_used_count-b.memory_used_count==1);
    JS_ThrowTypeError(ctx,"pending initial layout exception");JSValue pending=rt->current_exception;
    js_ic_initial_free(rt);rt->ic_initial=NULL;
    size_t old_limit=rt->malloc_ctx.malloc_state.malloc_limit;JS_SetMemoryLimit(rt,0);
    void *held[1024];unsigned count=0;
    while(count<countof(held)) {void *p=js_malloc_rt(rt,sizeof(JSICInitialCache));if(!p)break;held[count++]=p;}
    CHECK(count<countof(held));
    uint64_t fresh=js_ic_new_shape_id(rt);
    CHECK(js_ic_initial_identity(rt,JS_VALUE_GET_OBJ(proto),fresh)==fresh);
    CHECK(rt->ic_initial==&js_ic_disabled_initial);
    CHECK(JS_VALUE_GET_PTR(rt->current_exception)==JS_VALUE_GET_PTR(pending));
    fresh=js_ic_new_shape_id(rt);CHECK(js_ic_initial_identity(rt,JS_VALUE_GET_OBJ(proto),fresh)==fresh);
    JS_SetMemoryLimit(rt,old_limit);while(count)js_free_rt(rt,held[--count]);
    JSValue error=JS_GetException(ctx);const char *message=JS_ToCString(ctx,error);
    CHECK(message&&strstr(message,"pending initial layout"));JS_FreeCString(ctx,message);JS_FreeValue(ctx,error);
    JS_FreeValue(ctx,proto);rt->ic_initial=NULL;
}
static void wide_and_overflow(JSContext *ctx)
{
    JSRuntime *rt=ctx->rt;CHECK(rt->ic_shape_counter<UINT32_MAX);rt->ic_shape_counter=UINT32_MAX;
    JSValue proto=JS_NewObjectProto(ctx,JS_NULL);set(ctx,proto,"value",81);
    JSValue fn=eval(ctx,"(function(o){return o.value;})");uint64_t initial=0;
    for(unsigned i=0;i<8;i++) {
        JSValue root=JS_NewObjectProto(ctx,proto);if(!i)initial=id(root);CHECK(initial>UINT32_MAX&&id(root)==initial);
        get_is(ctx,fn,root,81);set(ctx,root,"added",1);JS_FreeValue(ctx,root);
    }
    rt->ic_shape_counter=UINT64_MAX-1;CHECK(js_ic_new_shape_id(rt)==UINT64_MAX);
    JSValue root=JS_NewObjectProto(ctx,proto);CHECK(id(root)==0);get_is(ctx,fn,root,81);
    CHECK(js_ic_new_shape_id(rt)==0);CHECK(rt->ic_shape_counter==UINT64_MAX);
    JS_FreeValue(ctx,root);JS_FreeValue(ctx,fn);JS_FreeValue(ctx,proto);
}
static void shutdown(void)
{
    JSRuntime *rt=JS_NewRuntime();CHECK(rt);JSContext *ctx=JS_NewContext(rt);CHECK(ctx);register_class(rt);
    JSValue proto=JS_NewObjectProtoClass(ctx,JS_NULL,probe_class),root=JS_NewObjectProto(ctx,proto);
    CHECK(rt->ic_initial&&rt->ic_initial!=&js_ic_disabled_initial);JS_FreeValue(ctx,root);
    JS_Throw(ctx,proto);unsigned before=finalized;JS_FreeContext(ctx);
    expect_disabled=TRUE;JS_FreeRuntime(rt);expect_disabled=FALSE;CHECK(finalized==before+1);
}
int main(int argc,char **argv)
{
    if(argc==2&&!strcmp(argv[1],"--allocator-quarantine"))require_reuse=FALSE;
    JSRuntime *rt=JS_NewRuntime();CHECK(rt);JSContext *ctx=JS_NewContext(rt);CHECK(ctx);register_class(rt);
    repeated_empty(ctx);real_constructors(ctx);distinct_and_private(ctx);getters_missing(ctx);header_flags(ctx);weak_death(ctx);collisions(ctx);
    memory_and_oom(ctx);wide_and_overflow(ctx);JS_FreeContext(ctx);JS_FreeRuntime(rt);shutdown();
    printf("initial layouts: %u checks passed, %u weak prototypes finalized\n",checks,finalized);return 0;
}
