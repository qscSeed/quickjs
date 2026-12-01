/* Exact miss counts and temporary hash-bucket ablation prove actual direct
 * slot hits. Restore every bucket before assertions or any further JS work. */
#define CONFIG_IC_TEST 1
#include "../quickjs.c"

static unsigned __maybe_unused checks;
#define CHECK(c) do { checks++; if (!(c)) { \
    fprintf(stderr,"named IC check %d: %s\n",__LINE__,#c); abort(); \
} } while (0)

#ifndef CONFIG_ASM_AARCH64
int main(void) { puts("named IC: native hit-path checks require AArch64"); return 0; }
#else
static JSValue eval(JSContext *ctx,const char *source)
{
    JSValue value=JS_Eval(ctx,source,strlen(source),"<ic-named>",JS_EVAL_TYPE_GLOBAL);
    CHECK(!JS_IsException(value));return value;
}
static JSFunctionBytecode *bytecode(JSValue fn)
{
    CHECK(JS_IsObject(fn)&&JS_VALUE_GET_OBJ(fn)->class_id==JS_CLASS_BYTECODE_FUNCTION);
    return JS_VALUE_GET_OBJ(fn)->u.func.function_bytecode;
}
static int integer(JSContext *ctx,JSValue value)
{
    int n=0;CHECK(!JS_IsException(value));CHECK(JS_ToInt32(ctx,&n,value)==0);
    JS_FreeValue(ctx,value);CHECK(ctx->rt->current_stack_frame==NULL);return n;
}
static int call_get(JSContext *ctx,JSValue fn,JSValue object)
{ return integer(ctx,JS_Call(ctx,fn,JS_UNDEFINED,1,&object)); }
static int call_set(JSContext *ctx,JSValue fn,JSValue object,int n)
{
    JSValue args[]={object,JS_NewInt32(ctx,n)};
    return integer(ctx,JS_Call(ctx,fn,JS_UNDEFINED,2,args));
}
static void set(JSContext *ctx,JSValue object,const char *name,int n)
{ CHECK(JS_SetPropertyStr(ctx,object,name,JS_NewInt32(ctx,n))==1); }

static void prove_get_hit(JSContext *ctx,JSValue fn,JSValue object,JSAtom atom,int expected)
{
    JSShape *shape=JS_VALUE_GET_OBJ(object)->shape;
    uint32_t *bucket=&shape->hash_table[atom&shape->prop_hash_mask],saved=*bucket;
    CHECK(saved!=0);
    uint64_t misses=js_ic_test_named_misses[0];
    *bucket=0;
    JSValue result=JS_Call(ctx,fn,JS_UNDEFINED,1,&object);
    *bucket=saved;
    CHECK(integer(ctx,result)==expected);
    CHECK(js_ic_test_named_misses[0]==misses);
}

static void check_loads(JSContext *ctx)
{
    JSValue a=JS_NewObject(ctx),b=JS_NewObject(ctx);
    set(ctx,a,"value",41);set(ctx,b,"value",42);
    CHECK(JS_VALUE_GET_OBJ(a)->shape==JS_VALUE_GET_OBJ(b)->shape);
    JSValue fn=eval(ctx,"(function(o){return o.value;})");
    JSFunctionBytecode *code=bytecode(fn);
    js_ic_test_named_misses[0]=0;
    CHECK(call_get(ctx,fn,a)==41);CHECK(js_ic_test_named_misses[0]==1);
    CHECK(js_ic_feedback(code)&&js_ic_feedback(code)->slot_count==1);
    CHECK(js_ic_feedback(code)->slots[0].state==JS_IC_MONOMORPHIC);
    JSAtom value=JS_NewAtom(ctx,"value");
    prove_get_hit(ctx,fn,a,value,41);
    prove_get_hit(ctx,fn,b,value,42);
    set(ctx,a,"extra",1);
    CHECK(call_get(ctx,fn,a)==41);CHECK(js_ic_test_named_misses[0]==2);
    CHECK(js_ic_feedback(code)->slots[0].state==JS_IC_POLYMORPHIC);
    prove_get_hit(ctx,fn,a,value,41);prove_get_hit(ctx,fn,b,value,42);
    CHECK(JS_DeleteProperty(ctx,a,value,JS_PROP_THROW)==1);
    JSValue result=JS_Call(ctx,fn,JS_UNDEFINED,1,&a);
    CHECK(JS_IsUndefined(result));JS_FreeValue(ctx,result);
    CHECK(js_ic_test_named_misses[0]==3);
    set(ctx,a,"value",43);
    CHECK(call_get(ctx,fn,a)==43);CHECK(js_ic_test_named_misses[0]==4);
    prove_get_hit(ctx,fn,a,value,43);
    JS_FreeAtom(ctx,value);JS_FreeValue(ctx,fn);JS_FreeValue(ctx,a);JS_FreeValue(ctx,b);
}

static void check_stores(JSContext *ctx)
{
    JSValue object=JS_NewObject(ctx);set(ctx,object,"value",1);
    JSValue fn=eval(ctx,"(function(o,v){o.value=v;return v;})");
    js_ic_test_named_misses[1]=0;
    CHECK(call_set(ctx,fn,object,7)==7);CHECK(js_ic_test_named_misses[1]==1);
    JSICFeedbackSlot *slot=js_ic_feedback(bytecode(fn))->slots;
    CHECK(slot->state==JS_IC_MONOMORPHIC&&slot->monomorphic.kind==JS_IC_STORE_FIELD);
    JSObject *obj=JS_VALUE_GET_OBJ(object);JSShape *shape=obj->shape;
    JSAtom atom=JS_NewAtom(ctx,"value");
    uint32_t *bucket=&shape->hash_table[atom&shape->prop_hash_mask],saved=*bucket;
    CHECK(saved!=0);*bucket=0;
    JSValue args[]={object,JS_NewInt32(ctx,9)};
    JSValue result=JS_Call(ctx,fn,JS_UNDEFINED,2,args);
    CHECK(obj->shape==shape);
    *bucket=saved;
    CHECK(integer(ctx,result)==9);CHECK(js_ic_test_named_misses[1]==1);
    CHECK(JS_VALUE_GET_INT(obj->prop[slot->monomorphic.property_index].u.value)==9);
    CHECK(JS_DefinePropertyValue(ctx,object,atom,JS_NewInt32(ctx,9),
                                 JS_PROP_CONFIGURABLE|JS_PROP_ENUMERABLE)==1);
    CHECK(call_set(ctx,fn,object,11)==11); /* sloppy read-only store */
    JSValue actual=JS_GetProperty(ctx,object,atom);CHECK(JS_VALUE_GET_INT(actual)==9);JS_FreeValue(ctx,actual);
    JSValue strict=eval(ctx,"(function(o,v){'use strict';o.value=v;})");
    result=JS_Call(ctx,strict,JS_UNDEFINED,2,args);CHECK(JS_IsException(result));
    JSValue exception=JS_GetException(ctx);CHECK(JS_IsError(ctx,exception));JS_FreeValue(ctx,exception);
    JS_FreeValue(ctx,strict);JS_FreeAtom(ctx,atom);JS_FreeValue(ctx,fn);JS_FreeValue(ctx,object);
}

static void check_shared_own_class(JSContext *ctx)
{
    JSClassID class_id=0;JSClassDef definition={"ICCustom",NULL,NULL,NULL,NULL};
    JS_NewClassID(&class_id);CHECK(JS_NewClass(ctx->rt,class_id,&definition)==0);
    JSValue a=JS_NewObject(ctx);
    JSValue b=JS_NewObjectProtoClass(ctx,ctx->class_proto[JS_CLASS_OBJECT],class_id);
    set(ctx,a,"value",17);set(ctx,b,"value",18);
    CHECK(JS_VALUE_GET_OBJ(a)->shape==JS_VALUE_GET_OBJ(b)->shape);
    JSValue fn=eval(ctx,"(function(o){return o.value;})");
    js_ic_test_named_misses[0]=0;
    CHECK(call_get(ctx,fn,a)==17);CHECK(call_get(ctx,fn,b)==18);
    CHECK(js_ic_test_named_misses[0]==1);
    CHECK(js_ic_feedback(bytecode(fn))->slots[0].count==1);
    JSAtom atom=JS_NewAtom(ctx,"value");
    prove_get_hit(ctx,fn,a,atom,17);prove_get_hit(ctx,fn,b,atom,18);
    JS_FreeAtom(ctx,atom);JS_FreeValue(ctx,fn);JS_FreeValue(ctx,a);JS_FreeValue(ctx,b);
}

static void check_compaction_and_value_owners(JSContext *ctx)
{
    JSValue object=JS_NewObjectProto(ctx,JS_NULL);
    for(unsigned i=0;i<32;i++){char name[32];snprintf(name,sizeof(name),"field%u",i);set(ctx,object,name,i);}
    JSValue fn=eval(ctx,"(function(o){return o.field31;})");
    js_ic_test_named_misses[0]=0;CHECK(call_get(ctx,fn,object)==31);
    uint32_t index=js_ic_feedback(bytecode(fn))->slots[0].monomorphic.property_index;
    for(unsigned i=0;i<20;i++){char name[32];snprintf(name,sizeof(name),"field%u",i);JSAtom atom=JS_NewAtom(ctx,name);CHECK(JS_DeleteProperty(ctx,object,atom,0)==1);JS_FreeAtom(ctx,atom);}
    CHECK(call_get(ctx,fn,object)==31);CHECK(js_ic_test_named_misses[0]==2);
    JSICFeedbackSlot *slot=js_ic_feedback(bytecode(fn))->slots;
    CHECK(slot->state==JS_IC_POLYMORPHIC&&slot->polymorphic[1].property_index<index);
    JSAtom atom=JS_NewAtom(ctx,"field31");prove_get_hit(ctx,fn,object,atom,31);
    JS_FreeAtom(ctx,atom);JS_FreeValue(ctx,object);JS_FreeValue(ctx,fn);

    object=JS_NewObjectProto(ctx,JS_NULL);
    JSValue child=JS_NewObject(ctx),other=JS_NewObject(ctx);
    CHECK(JS_SetPropertyStr(ctx,object,"value",JS_DupValue(ctx,child))==1);
    fn=eval(ctx,"(function(o){return o.value;})");
    for(unsigned i=0;i<3;i++){
        JSValue result=JS_Call(ctx,fn,JS_UNDEFINED,1,&object);
        CHECK(JS_VALUE_GET_PTR(result)==JS_VALUE_GET_PTR(child));
        CHECK(js_rc(JS_VALUE_GET_OBJ(child))->ref_count==3);
        JS_FreeValue(ctx,result);CHECK(js_rc(JS_VALUE_GET_OBJ(child))->ref_count==2);
    }
    CHECK(JS_SetPropertyStr(ctx,object,"value",JS_DupValue(ctx,other))==1);
    CHECK(js_rc(JS_VALUE_GET_OBJ(child))->ref_count==1);
    JSValue result=JS_Call(ctx,fn,JS_UNDEFINED,1,&object);
    CHECK(JS_VALUE_GET_PTR(result)==JS_VALUE_GET_PTR(other));JS_FreeValue(ctx,result);
    JS_FreeValue(ctx,object);JS_RunGC(ctx->rt);
    CHECK(js_rc(JS_VALUE_GET_OBJ(child))->ref_count==1&&js_rc(JS_VALUE_GET_OBJ(other))->ref_count==1);
    JS_FreeValue(ctx,fn);JS_FreeValue(ctx,child);JS_FreeValue(ctx,other);
}

static void check_length_and_method(JSContext *ctx)
{
    JSValue object=JS_NewObject(ctx);set(ctx,object,"length",23);
    JSValue length=eval(ctx,"(function(o){return o.length;})");
    js_ic_test_named_misses[0]=0;
    CHECK(call_get(ctx,length,object)==23);CHECK(js_ic_test_named_misses[0]==1);
    prove_get_hit(ctx,length,object,JS_ATOM_length,23);
    JSValue method=eval(ctx,"(function(){return this.length;})");
    CHECK(JS_SetPropertyStr(ctx,object,"method",method)==1);
    JSValue call=eval(ctx,"(function(o){return o.method();})");
    CHECK(call_get(ctx,call,object)==23);
    JSAtom atom=JS_NewAtom(ctx,"method");
    prove_get_hit(ctx,call,object,atom,23);
    JS_FreeAtom(ctx,atom);JS_FreeValue(ctx,call);JS_FreeValue(ctx,length);JS_FreeValue(ctx,object);
}

static void check_disabled_oom(JSContext *ctx)
{
    JSValue object=JS_NewObject(ctx);set(ctx,object,"value",99);
    JSValue fn=eval(ctx,"(function(o){return o.value;})");
    JSFunctionBytecode *b=bytecode(fn);JSRuntime *rt=ctx->rt;
    CHECK(js_ic_feedback(b)==NULL);
    size_t size=sizeof(JSFeedbackVector)+sizeof(JSICFeedbackSlot)+(b->byte_code_len+1)*sizeof(uint32_t);
    size_t limit=rt->malloc_ctx.malloc_state.malloc_limit;
    void *held[1024];size_t count=0;JSAtom atom=JS_NewAtom(ctx,"value");
    JS_ThrowTypeError(ctx,"IC OOM pending exception");JS_SetMemoryLimit(rt,0);
    while(count<countof(held)) {void *p=js_malloc_rt(rt,size);if(!p)break;held[count++]=p;}
    CHECK(count<countof(held));
    js_ic_test_named_misses[0]=0;
    js_ic_named_record(rt,b,0,object,atom,FALSE);
    JS_SetMemoryLimit(rt,limit);while(count)js_free_rt(rt,held[--count]);
    CHECK(js_ic_feedback(b)==&js_ic_disabled_feedback);
    JSValue exception=JS_GetException(ctx);const char *text=JS_ToCString(ctx,exception);
    CHECK(text&&strstr(text,"IC OOM pending exception"));
    JS_FreeCString(ctx,text);JS_FreeValue(ctx,exception);
    uint64_t misses=js_ic_test_named_misses[0];
    CHECK(call_get(ctx,fn,object)==99);CHECK(call_get(ctx,fn,object)==99);
    CHECK(js_ic_test_named_misses[0]==misses); /* no per-op allocation retries */
    JS_FreeAtom(ctx,atom);JS_FreeValue(ctx,fn);JS_FreeValue(ctx,object);
}

int main(void)
{
    JSRuntime *rt=JS_NewRuntime();CHECK(rt);JS_SetMaxStackSize(rt,8*1024*1024);
    JSContext *ctx=JS_NewContext(rt);CHECK(ctx);
    check_loads(ctx);check_stores(ctx);check_shared_own_class(ctx);check_compaction_and_value_owners(ctx);
    check_length_and_method(ctx);check_disabled_oom(ctx);
    JS_FreeContext(ctx);JS_FreeRuntime(rt);
    printf("named IC: %u checks passed; real primary/polymorphic loads and stores bypass hash lookup\n",checks);
    return 0;
}
#endif
