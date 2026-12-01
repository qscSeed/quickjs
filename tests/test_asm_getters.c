/* White-box coverage of accessor ownership, frame exits and lookup reuse. */
#define CONFIG_ASM_GETTER_TEST 1
#define CONFIG_ASM_PROTO_LOOKUP_TEST 1
#include "../quickjs.c"
#if !defined(CONFIG_ASM_AARCH64)
int main(void) { return 0; }
#else
static unsigned checks, polls, native_calls;
static JSContext *foreign_realm;
static JSValue poll_receiver;
static int abort_poll, delete_in_poll;
#define CHECK(c) do { checks++; if (!(c)) { fprintf(stderr,"getter check %d: %s\n",__LINE__,#c); abort(); } } while(0)
static JSValue eval(JSContext *ctx,const char *s) {
    JSValue v=JS_Eval(ctx,s,strlen(s),"<getter-test>",JS_EVAL_TYPE_GLOBAL);
    if(JS_IsException(v)){JSValue e=JS_GetException(ctx);const char *m=JS_ToCString(ctx,e);fprintf(stderr,"%s\n",m?m:"exception");abort();}
    return v;
}
static void reset(void) {
    memset(js_asm_test_getter_calls,0,sizeof(js_asm_test_getter_calls));
    memset(js_asm_test_field_get_calls,0,sizeof(js_asm_test_field_get_calls));
}
static uint64_t lookups(void) { return js_asm_test_field_get_calls[0]+js_asm_test_field_get_calls[1]+js_asm_test_field_get_calls[2]; }
static void integer(JSContext *ctx,JSValue f,JSValue o,int n) {
    JSValue v=JS_Call(ctx,f,JS_UNDEFINED,1,&o);int actual=0;
    CHECK(!JS_IsException(v));CHECK(JS_ToInt32(ctx,&actual,v)==0&&actual==n);
    JS_FreeValue(ctx,v);CHECK(ctx->rt->current_stack_frame==NULL);
}
static int interrupt(JSRuntime *rt,void *opaque) {
    JSContext *ctx=opaque;(void)rt;polls++;
    if(delete_in_poll){JSAtom a=JS_NewAtom(ctx,"value");CHECK(JS_DeleteProperty(ctx,poll_receiver,a,0)==1);JS_FreeAtom(ctx,a);delete_in_poll=0;}
    return abort_poll;
}
static JSValue arm(JSContext *ctx,JSValueConst t,int argc,JSValueConst *argv) {
    (void)t;(void)argc;(void)argv;ctx->interrupt_counter=1;return JS_UNDEFINED;
}
static JSValue force_gc(JSContext *ctx,JSValueConst t,int argc,JSValueConst *argv) {
    (void)t;(void)argc;(void)argv;JS_RunGC(ctx->rt);return JS_UNDEFINED;
}
static JSValue native_getter(JSContext *ctx,JSValueConst receiver) {
    CHECK(ctx==foreign_realm);CHECK(JS_IsObject(receiver));
    JSStackFrame *sf=ctx->rt->current_stack_frame;
    CHECK(sf&&sf->prev_frame&&JS_VALUE_GET_OBJ(sf->cur_func)->class_id==JS_CLASS_C_FUNCTION);
    CHECK(JS_VALUE_GET_OBJ(sf->prev_frame->cur_func)->class_id==JS_CLASS_BYTECODE_FUNCTION);
    native_calls++;return JS_NewInt32(ctx,113);
}
int main(void) {
    JSRuntime *rt=JS_NewRuntime();CHECK(rt);JS_SetMaxStackSize(rt,8*1024*1024);
    JSContext *ctx=JS_NewContext(rt);CHECK(ctx);
    JS_SetPropertyStr(ctx,ctx->global_obj,"arm",JS_NewCFunction(ctx,arm,"arm",0));
    JS_SetPropertyStr(ctx,ctx->global_obj,"forceGC",JS_NewCFunction(ctx,force_gc,"forceGC",0));
    JSValue read=eval(ctx,"(function(o){return o.value})");
    JSValue obj=eval(ctx,"({n:107,get value(){return this.n}})");
    JSProperty *pr;JSAtom atom=JS_NewAtom(ctx,"value");
    CHECK(find_own_property(&pr,JS_VALUE_GET_OBJ(obj),atom));
    JSObject *getter=pr->u.getset.getter;int rc=js_rc(getter)->ref_count;
    reset();for(int i=0;i<64;i++)integer(ctx,read,obj,107);
    CHECK(lookups()==0&&js_asm_test_getter_calls[0]==0&&js_asm_test_getter_calls[1]==0);
    CHECK(js_rc(getter)->ref_count==rc);
    JSValue length=eval(ctx,"(function(o){return o.length})"),ta=eval(ctx,"new Uint8Array(17)");
    reset();integer(ctx,length,ta,17);CHECK(lookups()==0&&js_asm_test_getter_calls[0]==0);
    JS_FreeValue(ctx,length);JS_FreeValue(ctx,ta);
    // The callee realm changes while the receiver still belongs to the caller.
    foreign_realm=JS_NewContext(rt);CHECK(foreign_realm);
    JSValue foreign=eval(foreign_realm,"(function(){return 109})"),other=JS_NewObject(ctx);
    CHECK(JS_DefinePropertyGetSet(ctx,other,atom,foreign,JS_UNDEFINED,JS_PROP_CONFIGURABLE)>=0);
    reset();integer(ctx,read,other,109);CHECK(lookups()==0&&js_asm_test_getter_calls[1]==0);
    JSValue native=JS_NewCFunction2(foreign_realm,(JSCFunction*)native_getter,"native getter",0,JS_CFUNC_getter,0);
    CHECK(JS_DefinePropertyGetSet(ctx,other,atom,native,JS_UNDEFINED,JS_PROP_CONFIGURABLE)>=0);
    reset();integer(ctx,read,other,113);CHECK(native_calls==1&&lookups()==0&&js_asm_test_getter_calls[0]==1);
    JS_FreeValue(ctx,other);JS_FreeContext(foreign_realm);
    JSValue armed=eval(ctx,"(function(o){arm();return o.value})");
    poll_receiver=obj;JS_SetInterruptHandler(rt,interrupt,ctx);
    polls=0;abort_poll=0;ctx->interrupt_counter=1000;integer(ctx,armed,obj,107);CHECK(polls==1&&js_rc(getter)->ref_count==rc);
    polls=0;abort_poll=1;ctx->interrupt_counter=1000;
    JSValue v=JS_Call(ctx,armed,JS_UNDEFINED,1,&obj);CHECK(JS_IsException(v));CHECK(polls==1);
    v=JS_GetException(ctx);JS_FreeValue(ctx,v);CHECK(js_rc(getter)->ref_count==rc&&rt->current_stack_frame==NULL);
    abort_poll=0;delete_in_poll=1;polls=0;ctx->interrupt_counter=1000;
    integer(ctx,armed,obj,107);CHECK(polls==1); // The descriptor was the sole original owner.
    JS_SetInterruptHandler(rt,NULL,NULL);JS_FreeValue(ctx,armed);JS_FreeValue(ctx,obj);
    // Each recursively retained getter must be released on native stack failure.
    obj=eval(ctx,"({get value(){return this.value}})");
    CHECK(find_own_property(&pr,JS_VALUE_GET_OBJ(obj),atom));getter=pr->u.getset.getter;rc=js_rc(getter)->ref_count;
    JS_SetMaxStackSize(rt,64*1024);v=JS_Call(ctx,read,JS_UNDEFINED,1,&obj);CHECK(JS_IsException(v));
    v=JS_GetException(ctx);JS_FreeValue(ctx,v);CHECK(js_rc(getter)->ref_count==rc&&rt->current_stack_frame==NULL);
    JS_SetMaxStackSize(rt,8*1024*1024);JS_FreeValue(ctx,obj);
    obj=eval(ctx,"({get value(){forceGC();delete this.value;forceGC();return 127}})");
    reset();integer(ctx,read,obj,127);CHECK(lookups()==0&&js_asm_test_getter_calls[1]==0);JS_FreeValue(ctx,obj);
    JS_FreeValue(ctx,read);JS_FreeAtom(ctx,atom);JS_RunGC(rt);JS_FreeContext(ctx);JS_FreeRuntime(rt);
    printf("getter frames: %u checks passed\n",checks);return 0;
}
#endif
