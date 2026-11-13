/* Arm the next bytecode branch from a native callback, so interruption
   exercises the fused branch's cold exit rather than a later loop goto. */
#include "../quickjs.c"
#if !defined(CONFIG_ASM_AARCH64)
int main(void) { return 0; }
#else
static unsigned checks, polls;
#define CHECK(c) do { checks++; if (!(c)) { fprintf(stderr,"captured-poll check %d: %s\n",__LINE__,#c);abort(); } } while (0)
static JSValue arm(JSContext *ctx,JSValueConst receiver,int argc,JSValueConst *argv)
{
    (void)receiver;(void)argc;(void)argv;ctx->interrupt_counter=1;return JS_UNDEFINED;
}
static int interrupt(JSRuntime *rt,void *opaque)
{
    (void)rt;(void)opaque;polls++;return 1;
}
static JSValue eval(JSContext *ctx,const char *s)
{
    JSValue v=JS_Eval(ctx,s,strlen(s),"<captured-poll>",JS_EVAL_TYPE_GLOBAL);
    CHECK(!JS_IsException(v));return v;
}
int main(void)
{
    JSRuntime *rt=JS_NewRuntime();CHECK(rt);JSContext *ctx=JS_NewContext(rt);CHECK(ctx);
    JSValue global=JS_GetGlobalObject(ctx);CHECK(JS_SetPropertyStr(ctx,global,"armCapturePoll",JS_NewCFunction(ctx,arm,"armCapturePoll",0))>=0);JS_FreeValue(ctx,global);
    JSValue init=eval(ctx,"var captureSeen=0,captureCaught=0,captureFinally=0; 0");JS_FreeValue(ctx,init);
    JSValue fn=eval(ctx,"(()=>{let bound=1;return function(x){armCapturePoll();try{if(x<=bound)captureSeen++;}catch(e){captureCaught++;}finally{captureFinally++;}}})()");
    JSFunctionBytecode *b=JS_VALUE_GET_OBJ(fn)->u.func.function_bytecode;
    unsigned sequences=0;
    for(int pc=0;pc<b->byte_code_len;){
        unsigned op=b->byte_code_buf[pc];CHECK(op<OP_COUNT);unsigned size=short_opcode_info(op).size;CHECK(size>0&&pc+size<=b->byte_code_len);
        if(op==OP_get_var_ref||op==OP_get_var_ref_check||(op>=OP_get_var_ref0&&op<=OP_get_var_ref3))
            if(pc+size+2<b->byte_code_len&&b->byte_code_buf[pc+size]==OP_lte&&b->byte_code_buf[pc+size+1]==OP_if_false8)sequences++;
        pc+=size;
    }
    CHECK(sequences==1);
    for(int x=0;x<=2;x+=2){
        JSValue arg=JS_NewInt32(ctx,x);polls=0;ctx->interrupt_counter=1000;JS_SetInterruptHandler(rt,interrupt,NULL);
        JSValue result=JS_Call(ctx,fn,JS_UNDEFINED,1,&arg);
        CHECK(JS_IsException(result)&&rt->current_exception_is_uncatchable);CHECK(polls==1);CHECK(rt->current_stack_frame==NULL);
        JS_SetInterruptHandler(rt,NULL,NULL);JSValue error=JS_GetException(ctx);CHECK(JS_IsError(ctx,error));JS_FreeValue(ctx,error);JS_FreeValue(ctx,result);
        JSValue flags=eval(ctx,"captureSeen+captureCaught+captureFinally");CHECK(JS_VALUE_GET_INT(flags)==0);JS_FreeValue(ctx,flags);
    }
    JSValue arg=JS_NewInt32(ctx,0),result=JS_Call(ctx,fn,JS_UNDEFINED,1,&arg);CHECK(!JS_IsException(result));JS_FreeValue(ctx,result);
    JSValue flags=eval(ctx,"captureSeen===1&&captureCaught===0&&captureFinally===1");CHECK(JS_ToBool(ctx,flags)==1);JS_FreeValue(ctx,flags);
    JS_FreeValue(ctx,fn);JS_FreeContext(ctx);JS_FreeRuntime(rt);printf("captured poll: %u checks passed\n",checks);return 0;
}
#endif
