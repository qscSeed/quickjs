/* The runtime feedback word is canonical and immediately before every cpool,
 * including empty/debug/stripped/ROM bytecode and mixed native/C activations. */
#include "../quickjs.c"
#if defined(__unix__) || defined(__APPLE__)
#include <sys/mman.h>
#include <unistd.h>
#endif
static unsigned checks;
#define CHECK(c) do { checks++;if(!(c)){fprintf(stderr,"cpool IC %d: %s\n",__LINE__,#c);abort();} } while(0)
static JSFunctionBytecode *code(JSValue fn)
{ CHECK(JS_IsObject(fn));return JS_VALUE_GET_OBJ(fn)->u.func.function_bytecode; }
static JSValue eval(JSContext *ctx,const char *source,int flags)
{
    JSValue value=JS_Eval(ctx,source,strlen(source),"length",JS_EVAL_TYPE_GLOBAL|flags);
    if(JS_IsException(value)){JSValue e=JS_GetException(ctx);const char *s=JS_ToCString(ctx,e);fprintf(stderr,"%s\n",s?s:"exception");abort();}
    return value;
}
static void layout(JSFunctionBytecode *b)
{
    CHECK(b->cpool);
    CHECK((uint8_t *)b->cpool-sizeof(JSFunctionCpoolHeader)>=(uint8_t *)b);
    CHECK((uintptr_t)b->cpool%_Alignof(JSValue)==0);
#if UINTPTR_MAX == UINT64_MAX
    /* Frozen 8d29660 allocation offsets, independent of the new header size. */
    CHECK((uint8_t *)b->cpool-(uint8_t *)b==(b->has_debug?136:104));
#endif
    CHECK(((JSFunctionCpoolHeader *)b->cpool)[-1].feedback==js_ic_feedback(b));
    for(int i=0;i<b->cpool_count;i++)if(JS_VALUE_GET_TAG(b->cpool[i])==JS_TAG_FUNCTION_BYTECODE)
        layout(JS_VALUE_GET_PTR(b->cpool[i]));
}
static double number(JSContext *ctx,JSValue value)
{ double result;CHECK(!JS_IsException(value)&&JS_ToFloat64(ctx,&result,value)==0);JS_FreeValue(ctx,value);return result; }
static void warm(JSContext *ctx,JSValue fn,JSValue object,double expected)
{
    JSFunctionBytecode *b=code(fn);layout(b);
    CHECK(number(ctx,JS_Call(ctx,fn,JS_UNDEFINED,1,&object))==expected);
    JSFeedbackVector *feedback=js_ic_feedback_prepare(ctx->rt,b);CHECK(feedback&&feedback->slot_count);
    CHECK(js_ic_feedback(b)==feedback);
    for(unsigned i=0;i<8;i++)CHECK(number(ctx,JS_Call(ctx,fn,JS_UNDEFINED,1,&object))==expected);
    CHECK(js_ic_feedback(b)==feedback);
}
static void roundtrip(JSContext *ctx,BOOL stripped,BOOL constants)
{
    int strip_flags=ctx->rt->strip_flags;
    JS_SetStripInfo(ctx->rt,stripped?JS_STRIP_DEBUG:0);
    JSValue script=eval(ctx,constants?"(function(length){return length.length+0.125;})":"(function(length){return length.length;})",
                        JS_EVAL_FLAG_COMPILE_ONLY);
    JS_SetStripInfo(ctx->rt,strip_flags);
    JSFunctionBytecode *root=JS_VALUE_GET_PTR(script);layout(root);
    JSValue fn=JS_EvalFunction(ctx,JS_DupValue(ctx,script));CHECK(!JS_IsException(fn));
    JSFunctionBytecode *b=code(fn);CHECK(b->has_debug==!stripped);
    CHECK(constants?b->cpool_count>0:b->cpool_count==0);CHECK(!js_ic_feedback(b));layout(b);
    size_t size,cold_size;uint8_t *cold=JS_WriteObject(ctx,&cold_size,script,JS_WRITE_OBJ_BYTECODE);CHECK(cold);
    JSValue object=JS_NewObject(ctx);CHECK(JS_SetPropertyStr(ctx,object,"length",JS_NewInt32(ctx,31))==1);
    warm(ctx,fn,object,31+(constants?0.125:0));
    uint8_t *bytes=JS_WriteObject(ctx,&size,script,JS_WRITE_OBJ_BYTECODE);CHECK(bytes&&size==cold_size&&!memcmp(cold,bytes,size));
    JSMemoryUsage before,after;JS_RunGC(ctx->rt);JS_ComputeMemoryUsage(ctx->rt,&before);
    /* Failed reads after partial bytecode/constant allocation must also find
     * a valid zero-initialized prefix during cleanup. */
    for(size_t length=1;length<size;length++) {
        JSValue failed=JS_ReadObject(ctx,bytes,length,JS_READ_OBJ_BYTECODE);
        CHECK(JS_IsException(failed));CHECK(JS_HasException(ctx));JS_FreeValue(ctx,JS_GetException(ctx));
    }
    JS_RunGC(ctx->rt);JS_ComputeMemoryUsage(ctx->rt,&after);
    CHECK(after.js_func_count==before.js_func_count&&after.js_func_size==before.js_func_size);
    for(unsigned rom=0;rom<2;rom++) {
        const uint8_t *input=bytes;
#if defined(__unix__) || defined(__APPLE__)
        size_t page=(size_t)sysconf(_SC_PAGESIZE),mapped_size=(size+page-1)/page*page;
        void *mapping=NULL;
        if(rom){mapping=mmap(NULL,mapped_size,PROT_READ|PROT_WRITE,MAP_ANON|MAP_PRIVATE,-1,0);CHECK(mapping!=MAP_FAILED);memcpy(mapping,bytes,size);CHECK(!mprotect(mapping,mapped_size,PROT_READ));input=mapping;}
#endif
        JSValue copy=JS_ReadObject(ctx,input,size,JS_READ_OBJ_BYTECODE|(rom?JS_READ_OBJ_ROM_DATA:0));CHECK(!JS_IsException(copy));
        JSFunctionBytecode *loaded=JS_VALUE_GET_PTR(copy);layout(loaded);CHECK(!js_ic_feedback(loaded));
        JSValue other=JS_EvalFunction(ctx,JS_DupValue(ctx,copy));CHECK(!JS_IsException(other));
        JSFunctionBytecode *child=code(other);CHECK(!js_ic_feedback(child));CHECK(child!=b);
        warm(ctx,other,object,31+(constants?0.125:0));CHECK(js_ic_feedback(child)!=js_ic_feedback(b));
        if(rom){CHECK(child->read_only_bytecode);CHECK((uintptr_t)child->cpool<(uintptr_t)input||(uintptr_t)child->cpool>=(uintptr_t)input+size);CHECK(!memcmp(input,bytes,size));}
        JS_FreeValue(ctx,other);JS_FreeValue(ctx,copy);JS_RunGC(ctx->rt);
#if defined(__unix__) || defined(__APPLE__)
        if(mapping)CHECK(!munmap(mapping,mapped_size));
#endif
    }
    /* A disabled cache uses the same canonical word, including with no pool. */
    JSFeedbackVector *saved=js_ic_feedback(b);js_ic_feedback_set(b,&js_ic_disabled_feedback);
    CHECK(number(ctx,JS_Call(ctx,fn,JS_UNDEFINED,1,&object))==31+(constants?0.125:0));
    CHECK(js_ic_feedback(b)==&js_ic_disabled_feedback);js_ic_feedback_set(b,saved);
    js_free(ctx,cold);js_free(ctx,bytes);JS_FreeValue(ctx,fn);JS_FreeValue(ctx,script);JS_FreeValue(ctx,object);
}
static JSValue nested_fn;
static JSValue reenter(JSContext *ctx,JSValueConst this_val,int argc,JSValueConst *argv)
{ (void)this_val;CHECK(argc==1);return JS_Call(ctx,nested_fn,JS_UNDEFINED,1,argv); }
static void activations(JSContext *ctx)
{
    JSValue object=eval(ctx,"({x:11,y:22})",0);
    nested_fn=eval(ctx,"(function(o){return o.y;})",0);CHECK(code(nested_fn)->cpool_count==0);
    warm(ctx,nested_fn,object,22);
    JSValue global=JS_GetGlobalObject(ctx);CHECK(JS_SetPropertyStr(ctx,global,"bridge",JS_NewCFunction(ctx,reenter,"bridge",1))==1);
    JSValue direct=eval(ctx,"(function(o,f){f(o);return o.x;})",0);
    JSValue mixed=eval(ctx,"(function(o){var n=bridge(o);return o.x*100+n;})",0);
    JSValue args[]={object,nested_fn};
    for(unsigned i=0;i<32;i++) {
        CHECK(number(ctx,JS_Call(ctx,direct,JS_UNDEFINED,2,args))==11);
        CHECK(number(ctx,JS_Call(ctx,mixed,JS_UNDEFINED,1,&object))==1122);
    }
    layout(code(direct));layout(code(mixed));
    JSValue factory=eval(ctx,"(function(n){return function(o){return o.x+n;};})",0),a=JS_NewInt32(ctx,1),b=JS_NewInt32(ctx,2);
    JSValue first=JS_Call(ctx,factory,JS_UNDEFINED,1,&a),second=JS_Call(ctx,factory,JS_UNDEFINED,1,&b);
    CHECK(code(first)==code(second));warm(ctx,first,object,12);
    JSFeedbackVector *feedback=js_ic_feedback(code(first));JS_FreeValue(ctx,first);JS_RunGC(ctx->rt);
    CHECK(number(ctx,JS_Call(ctx,second,JS_UNDEFINED,1,&object))==13);CHECK(js_ic_feedback(code(second))==feedback);
    JS_FreeValue(ctx,second);JS_FreeValue(ctx,factory);JS_FreeValue(ctx,direct);JS_FreeValue(ctx,mixed);
    JS_FreeValue(ctx,nested_fn);nested_fn=JS_UNDEFINED;JS_FreeValue(ctx,object);JS_FreeValue(ctx,global);
}
static void accounting(JSContext *ctx)
{
    for(unsigned stripped=0;stripped<2;stripped++) {
        int strip_flags=ctx->rt->strip_flags;JS_SetStripInfo(ctx->rt,stripped?JS_STRIP_DEBUG:0);
        JSValue fn=eval(ctx,"(function(){return 17;})",0);JS_SetStripInfo(ctx->rt,strip_flags);
        JSFunctionBytecode *b=code(fn);CHECK(!b->cpool_count&&!b->closure_var_count&&!b->arg_count&&!b->var_count);layout(b);
        JSMemoryUsage_helper memory={0};compute_bytecode_size(b,&memory);
        int64_t expected=stripped?104:136;
        if(b->has_debug&&b->debug.source)expected+=b->debug.source_len+1;
        CHECK(memory.js_func_size==expected);CHECK(number(ctx,JS_Call(ctx,fn,JS_UNDEFINED,0,NULL))==17);
        JS_FreeValue(ctx,fn);
    }
}
int main(void)
{
    JSRuntime *rt=JS_NewRuntime();CHECK(rt);JS_SetMaxStackSize(rt,8*1024*1024);
    JSContext *ctx=JS_NewContext(rt);CHECK(ctx);
    for(unsigned stripped=0;stripped<2;stripped++)for(unsigned constants=0;constants<2;constants++)roundtrip(ctx,stripped,constants);
    activations(ctx);accounting(ctx);JS_FreeContext(ctx);JS_FreeRuntime(rt);
    printf("cpool feedback: %u checks passed\n",checks);return 0;
}
