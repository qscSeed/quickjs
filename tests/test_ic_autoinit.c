/* Delayed prototype initialization must refresh a recorded fallback once.
 * Named/keyed calls retain the original receiver; actual hits bypass lookup. */
#define CONFIG_IC_TEST 1
#include "../quickjs.c"
#include "ic-site-test.h"
static unsigned checks;
#define CHECK(c) do { checks++; if (!(c)) { \
    fprintf(stderr,"autoinit IC check %d: %s\n",__LINE__,#c);abort(); \
} } while (0)
static JSValue eval(JSContext *ctx,const char *source) {
    JSValue v=JS_Eval(ctx,source,strlen(source),"<ic-autoinit>",JS_EVAL_TYPE_GLOBAL);
    CHECK(!JS_IsException(v));return v;
}
static JSValue self(JSContext *ctx,JSValueConst receiver,int argc,JSValueConst *argv)
{ return JS_DupValue(ctx,receiver); }
static const JSCFunctionListEntry methods[]={JS_CFUNC_DEF("method",0,self)};
static JSValue invoke(JSContext *ctx,JSValue fn,JSValue root,JSValue key) {
    JSValue args[]={root,key};return JS_Call(ctx,fn,JS_UNDEFINED,2,args);
}
static void result_is(JSContext *ctx,JSValue result,JSValue root,BOOL call) {
    CHECK(!JS_IsException(result));CHECK(ctx->rt->current_stack_frame==NULL);
    if(call)CHECK(JS_VALUE_GET_PTR(result)==JS_VALUE_GET_PTR(root));
    else CHECK(JS_IsFunction(ctx,result));
    JS_FreeValue(ctx,result);
}
#ifdef CONFIG_ASM_AARCH64
static JSFunctionBytecode *bytecode(JSValue fn) {
    CHECK(JS_IsObject(fn)&&JS_VALUE_GET_OBJ(fn)->class_id==JS_CLASS_BYTECODE_FUNCTION);
    return JS_VALUE_GET_OBJ(fn)->u.func.function_bytecode;
}
static JSICHandler *record(JSValue fn) {
    JSFeedbackVector *v=js_ic_feedback(bytecode(fn));CHECK(v&&v->slot_count==1);
    JSICFeedbackSlot *slot=v->slots;
    CHECK(slot->state==JS_IC_MONOMORPHIC||slot->state==JS_IC_POLYMORPHIC);
    /* Each fixture follows one receiver through initialization. Its newest
     * layout is the primary; do not assume it is at the end of the array. */
    return &slot->monomorphic;
}
#endif
static void initialized(JSContext *ctx,unsigned depth,BOOL keyed,BOOL method_call) {
    JSValue holder=JS_NewObjectProto(ctx,JS_NULL);
    CHECK(JS_SetPropertyFunctionList(ctx,holder,methods,countof(methods))==0);
    JSValue mid=depth==2?JS_NewObjectProto(ctx,holder):JS_UNDEFINED;
    JSValue root=depth?JS_NewObjectProto(ctx,depth==2?mid:holder):JS_DupValue(ctx,holder);
    const char *source=method_call?(keyed?"(function(o,k){return o[k]();})":"(function(o){return o.method();})"):
        (keyed?"(function(o,k){return o[k];})":"(function(o){return o.method;})");
    JSValue fn=eval(ctx,source);JSAtom atom=JS_NewAtom(ctx,"method");JSValue key=JS_AtomToValue(ctx,atom);
    JSObject *proto=JS_VALUE_GET_OBJ(holder);JSProperty *value;
    JSShapeProperty *property=find_own_property(&value,proto,atom);CHECK(property);
    CHECK((property->flags&JS_PROP_TMASK)==JS_PROP_AUTOINIT);
#ifdef CONFIG_ASM_AARCH64
    JSObject *object=JS_VALUE_GET_OBJ(root);uint64_t identity=object->shape->ic_shape_id;
    uint64_t *misses=keyed?js_ic_test_keyed_misses:js_ic_test_named_misses;
    uint64_t before=misses[0];
#endif
    result_is(ctx,invoke(ctx,fn,root,key),root,method_call);
    property=find_own_property(&value,proto,atom);CHECK(property&&!(property->flags&JS_PROP_TMASK));
#ifdef CONFIG_ASM_AARCH64
    CHECK(misses[0]==before+1);JSICHandler *h=record(fn);CHECK(h->kind==JS_IC_FALLBACK);
    if(depth) {
        CHECK(object->shape->ic_shape_id==identity);CHECK(h->validity&&!h->validity->valid);
        CHECK(h->validity->dependency_count==depth);
    } else {CHECK(object->shape->ic_shape_id!=identity);CHECK(!h->validity);}
#endif
    result_is(ctx,invoke(ctx,fn,root,key),root,method_call);
#ifdef CONFIG_ASM_AARCH64
    CHECK(misses[0]==before+2);h=record(fn);
    CHECK(h->kind==(depth?JS_IC_LOAD_PROTO_FIELD:JS_IC_LOAD_FIELD));
    if(depth)CHECK(h->validity&&h->validity->valid);
    before=misses[0];
#endif
    for(unsigned i=0;i<32;i++) {
#ifdef CONFIG_ASM_AARCH64
        uint32_t *bucket=&proto->shape->hash_table[atom&proto->shape->prop_hash_mask],saved=*bucket;
        CHECK(saved);*bucket=0;
#endif
        JSValue result=invoke(ctx,fn,root,key);
#ifdef CONFIG_ASM_AARCH64
        *bucket=saved;
#endif
        result_is(ctx,result,root,method_call);
    }
#ifdef CONFIG_ASM_AARCH64
    CHECK(misses[0]==before);
    JSICValidityCell *cell=h->validity;if(cell)cell->ref_count++;
#endif
    JS_FreeValue(ctx,root);JS_FreeValue(ctx,mid);JS_FreeValue(ctx,holder);JS_RunGC(ctx->rt);
#ifdef CONFIG_ASM_AARCH64
    if(cell){CHECK(!cell->valid);for(uint32_t i=0;i<cell->dependency_count;i++)CHECK(!cell->dependencies[i].shape);}
#endif
    JS_FreeValue(ctx,fn);
#ifdef CONFIG_ASM_AARCH64
    if(cell){CHECK(cell->ref_count==1);js_ic_cell_release(ctx->rt,cell);}
#endif
    JS_FreeValue(ctx,key);JS_FreeAtom(ctx,atom);
}
static int number(JSContext *ctx,JSValue value) {
    int n=0;CHECK(!JS_IsException(value));CHECK(JS_ToInt32(ctx,&n,value)==0);JS_FreeValue(ctx,value);return n;
}
static void module_reference(JSContext *ctx) {
    const char *source="export let value=73; export function change(v){value=v;}";
    JSValue module=JS_Eval(ctx,source,strlen(source),"autoinit-export.mjs",JS_EVAL_TYPE_MODULE|JS_EVAL_FLAG_COMPILE_ONLY);
    CHECK(!JS_IsException(module));CHECK(JS_VALUE_GET_TAG(module)==JS_TAG_MODULE);
    JSModuleDef *m=JS_VALUE_GET_PTR(module);CHECK(JS_ResolveModule(ctx,module)==0);
    JSValue result=JS_EvalFunction(ctx,module);CHECK(!JS_IsException(result));JS_FreeValue(ctx,result);
    JSContext *job_ctx;int status;while((status=JS_ExecutePendingJob(ctx->rt,&job_ctx))>0){}CHECK(status==0);
    JSAtom atom=JS_NewAtom(ctx,"value");JSValue key=JS_AtomToValue(ctx,atom);
    JSValue holder=JS_NewObjectProto(ctx,JS_NULL),root=JS_NewObjectProto(ctx,holder);
    /* Use the real module initializer and its real exported variable. Its
     * one-time result is VARREF, which must remain a stable safe fallback. */
    CHECK(JS_DefineAutoInitProperty(ctx,holder,atom,JS_AUTOINIT_ID_MODULE_NS,m,JS_PROP_C_W_E)==1);
    JSValue fn=eval(ctx,"(function(o){return o.value;})");
#ifdef CONFIG_ASM_AARCH64
    uint64_t before=js_ic_test_named_misses[0];
#endif
    CHECK(number(ctx,invoke(ctx,fn,root,key))==73);
#ifdef CONFIG_ASM_AARCH64
    JSICHandler *h=record(fn);CHECK(h->kind==JS_IC_FALLBACK&&h->validity&&!h->validity->valid);
    CHECK(js_ic_test_named_misses[0]==before+1);
#endif
    CHECK(number(ctx,invoke(ctx,fn,root,key))==73);
#ifdef CONFIG_ASM_AARCH64
    h=record(fn);CHECK(h->kind==JS_IC_FALLBACK&&!h->validity);CHECK(js_ic_test_named_misses[0]==before+2);
    before=js_ic_test_named_misses[0];
#endif
    JSValue ns=JS_GetModuleNamespace(ctx,m);CHECK(!JS_IsException(ns));
    JSValue change=JS_GetPropertyStr(ctx,ns,"change"),arg=JS_NewInt32(ctx,74);
    result=JS_Call(ctx,change,JS_UNDEFINED,1,&arg);CHECK(!JS_IsException(result));JS_FreeValue(ctx,result);
    for(unsigned i=0;i<32;i++)CHECK(number(ctx,invoke(ctx,fn,root,key))==74);
#ifdef CONFIG_ASM_AARCH64
    CHECK(js_ic_test_named_misses[0]==before);CHECK(record(fn)->kind==JS_IC_FALLBACK&&!record(fn)->validity);
#endif
    JS_FreeValue(ctx,change);JS_FreeValue(ctx,ns);JS_FreeValue(ctx,fn);JS_FreeValue(ctx,root);JS_FreeValue(ctx,holder);
    JS_FreeValue(ctx,key);JS_FreeAtom(ctx,atom);
}
#ifdef CONFIG_ASM_AARCH64
static void changed_before_initialization(JSContext *ctx,BOOL keyed,BOOL oom) {
    JSValue holder=JS_NewObjectProto(ctx,JS_NULL),root=JS_NewObjectProto(ctx,holder);
    CHECK(JS_SetPropertyFunctionList(ctx,holder,methods,countof(methods))==0);
    JSAtom atom=JS_NewAtom(ctx,"method");JSValue key=JS_AtomToValue(ctx,atom);
    JSValue fn=eval(ctx,keyed?"(function(o,k){return o[k];})":"(function(o){return o.method;})");
    JSFunctionBytecode *code=bytecode(fn);JSFeedbackVector *v=js_ic_feedback_prepare(ctx->rt,code);CHECK(v&&v->slot_count==1);
    size_t limit=ctx->rt->malloc_ctx.malloc_state.malloc_limit;JSValue pending=JS_UNDEFINED;
    void *held[1024];size_t held_count=0;
    if(oom) {
        JS_ThrowTypeError(ctx,"pending before optional observation");pending=JS_DupValue(ctx,ctx->rt->current_exception);
        JS_SetMemoryLimit(ctx->rt,0);
        while(held_count<countof(held)) {
            void *block=js_malloc_rt(ctx->rt,sizeof(JSICValidityCell)+sizeof(JSICDependency));
            if(!block)break;
            held[held_count++]=block;
        }
        CHECK(held_count<countof(held));
    }
    if(keyed)js_ic_keyed_record(ctx->rt,code,ic_site_pc(code,0),root,atom,FALSE);
    else js_ic_named_record(ctx->rt,code,ic_site_pc(code,0),root,atom,FALSE);
    if(oom) {
        JS_SetMemoryLimit(ctx->rt,limit);while(held_count)js_free_rt(ctx->rt,held[--held_count]);
        JSValue error=JS_GetException(ctx);
        CHECK(JS_VALUE_GET_PTR(error)==JS_VALUE_GET_PTR(pending));JS_FreeValue(ctx,error);JS_FreeValue(ctx,pending);
    }
    JSICHandler *h=record(fn);CHECK(h->kind==JS_IC_FALLBACK);
    uint64_t *misses=keyed?js_ic_test_keyed_misses:js_ic_test_named_misses;uint64_t before=misses[0];
    if(oom) {
        CHECK(!h->validity);
        for(unsigned i=0;i<32;i++)result_is(ctx,invoke(ctx,fn,root,key),root,FALSE);
        if(keyed) {
            /* The existing keyed C fallback already records before lookup.
             * Once memory is available it observes initialization, refreshes
             * once, and then all later accesses hit the prototype field. */
            CHECK(misses[0]==before+2);CHECK(record(fn)->kind==JS_IC_LOAD_PROTO_FIELD);
            CHECK(record(fn)->validity&&record(fn)->validity->valid);
        } else {CHECK(misses[0]==before);CHECK(!record(fn)->validity);}
    } else {
        CHECK(h->validity&&h->validity->valid);
        JSValue getter=JS_NewCFunction(ctx,self,"get",0);
        CHECK(JS_DefinePropertyGetSet(ctx,holder,atom,getter,JS_UNDEFINED,JS_PROP_CONFIGURABLE)==1);
        CHECK(!h->validity->valid);
        result_is(ctx,invoke(ctx,fn,root,key),root,TRUE);CHECK(misses[0]==before+1);
        h=record(fn);CHECK(h->kind==JS_IC_LOAD_GETTER&&h->validity&&h->validity->valid);
        JSObject *proto=JS_VALUE_GET_OBJ(holder);uint32_t *bucket=&proto->shape->hash_table[atom&proto->shape->prop_hash_mask],saved=*bucket;
        CHECK(saved);before=misses[0];*bucket=0;JSValue result=invoke(ctx,fn,root,key);*bucket=saved;
        result_is(ctx,result,root,TRUE);CHECK(misses[0]==before);
    }
    JS_FreeValue(ctx,fn);JS_FreeValue(ctx,root);JS_FreeValue(ctx,holder);JS_FreeValue(ctx,key);JS_FreeAtom(ctx,atom);
}
#endif
int main(void) {
    JSRuntime *rt=JS_NewRuntime();CHECK(rt);JSContext *ctx=JS_NewContext(rt);CHECK(ctx);
    for(unsigned depth=0;depth<3;depth++)for(unsigned keyed=0;keyed<2;keyed++)for(unsigned call=0;call<2;call++)
        initialized(ctx,depth,keyed,call);
    module_reference(ctx);
#ifdef CONFIG_ASM_AARCH64
    for(unsigned keyed=0;keyed<2;keyed++)for(unsigned oom=0;oom<2;oom++)changed_before_initialization(ctx,keyed,oom);
#endif
    JS_FreeContext(ctx);JS_FreeRuntime(rt);printf("autoinit IC: %u checks\n",checks);return 0;
}
