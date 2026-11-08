/* Exercise assembly-owned frames and count accidental ordinary JS fallbacks.
 * Include the core so the test can inspect private call counters and frames. */
#define CONFIG_ASM_CALL_TEST 1
#include "../quickjs.c"

static unsigned checks, polls;
#define CHECK(c) do { checks++; if (!(c)) { \
    fprintf(stderr, "JS call check failed at %d: %s\n", __LINE__, #c); abort(); \
} } while (0)

static void eval_int(JSContext *ctx, const char *source, int expected)
{
    JSValue result = JS_Eval(ctx, source, strlen(source), "<direct-js-call>",
                             JS_EVAL_TYPE_GLOBAL);
    if (JS_IsException(result)) {
        JSValue error = JS_GetException(ctx);
        const char *text = JS_ToCString(ctx, error);
        fprintf(stderr, "unexpected exception: %s\n", text ? text : "?");
        abort();
    }
    int actual;
    CHECK(JS_ToInt32(ctx, &actual, result) == 0 && actual == expected);
    JS_FreeValue(ctx, result);
    CHECK(ctx->rt->current_stack_frame == NULL);
    CHECK(js_asm_test_c_bytecode_calls == 0);
}
static int on_interrupt(JSRuntime *rt, void *opaque)
{
    (void)rt; (void)opaque;
    polls++;
    return 0;
}
static void test_tail(JSContext *ctx, const char *source, int method, int expected)
{
    JSValue fn = JS_Eval(ctx, source, strlen(source), "<direct-tail>", JS_EVAL_TYPE_GLOBAL);
    CHECK(!JS_IsException(fn));
    JSFunctionBytecode *b = JS_VALUE_GET_OBJ(fn)->u.func.function_bytecode;
    int found = 0;
    for (int pc = 0; pc < b->byte_code_len;) {
        int op = b->byte_code_buf[pc];
        if (op == (method ? OP_call_method : OP_call)) {
            b->byte_code_buf[pc] = method ? OP_tail_call_method : OP_tail_call;
            found++;
        } else if (op == (method ? OP_tail_call_method : OP_tail_call)) {
            found++;
        }
        pc += short_opcode_info(op).size;
    }
    CHECK(found == 1);
    JSValue result = JS_Call(ctx, fn, JS_UNDEFINED, 0, NULL);
    int actual;
    CHECK(!JS_IsException(result) && JS_ToInt32(ctx, &actual, result) == 0 && actual == expected);
    JS_FreeValue(ctx, result);
    JS_FreeValue(ctx, fn);
    CHECK(ctx->rt->current_stack_frame == NULL && js_asm_test_c_bytecode_calls == 0);
}
int main(void)
{
    JSRuntime *rt = JS_NewRuntime();
    JSContext *ctx = JS_NewContext(rt);
    CHECK(rt && ctx);
    eval_int(ctx, "function f0(){return 7} function f1(a){return a}"
        "function f2(a,b){return a+b} function f3(a,b,c){return a+b+c}"
        "function f4(a,b,c,d){return a+b+c+d}"
        "f0()+f1(1)+f2(1,2)+f3(1,2,3)+f4(1,2,3,4)", 27);
    eval_int(ctx, "function missing(a,b,c){return a===4 && b===undefined && "
        "c===undefined && arguments.length===1} missing(4)", 1);
    eval_int(ctx, "function mapped(a,b){arguments[0]=9; return a+b} mapped(1,2)", 11);
    eval_int(ctx, "function extra(a){return arguments.length+arguments[3]} extra(1,2,3,4)", 8);
    eval_int(ctx, "var holder={n:3,f:function(a,b){return this.n+(a||0)+(b||0)}};"
        "holder.f()+holder.f(4)+holder.f(4,5)", 22);
    eval_int(ctx, "function rec(n){return n?rec(n-1)+1:0} rec(400)", 400);
    eval_int(ctx, "function outer(a,b){var x=3; return function(){return ++x+a+(b||0)}}"
        "var captured=outer(5); captured()+captured()", 19);
    eval_int(ctx, "function evalframe(a){var b=4; return eval('a+b')} evalframe(3)", 7);
    eval_int(ctx, "function fail(){throw new Error('direct-boom')}"
        "function middle(){return fail()} var caught=0;"
        "try{middle()}catch(e){caught=e.stack.includes('middle')&&e.stack.includes('fail')}"
        "caught", 1);
    eval_int(ctx, "var order=0; function fin(){try{return f0()}finally{order=5}}"
        "fin()+order", 12);
    // Expiry must invoke the interrupt service, never the C bytecode-call entry.
    JS_SetInterruptHandler(rt, on_interrupt, NULL);
    ctx->interrupt_counter = 1;
    eval_int(ctx, "f0()", 7);
    CHECK(polls > 0);
    eval_int(ctx, "var total=0; for(var i=0;i<30000;i++) total+=f0(); total", 210000);
    JS_SetInterruptHandler(rt, NULL, NULL);
    // Cross-realm globals/this and caller frame restoration.
    JSContext *other = JS_NewContext(rt);
    JSValue fn = JS_Eval(other, "globalThis.realmNumber=31; (function(){return this.realmNumber})",
                        strlen("globalThis.realmNumber=31; (function(){return this.realmNumber})"),
                        "<other-realm>", JS_EVAL_TYPE_GLOBAL);
    CHECK(!JS_IsException(fn));
    JSValue global = JS_GetGlobalObject(ctx);
    CHECK(JS_SetPropertyStr(ctx, global, "foreignFunction", fn) > 0);
    JS_FreeValue(ctx, global);
    eval_int(ctx, "foreignFunction()", 31);
    // An overflowing child must unwind through catches and restore current_frame.
    JS_SetMaxStackSize(rt, 256 * 1024);
    eval_int(ctx, "var overflowCaught=0; try{rec(100000)}catch(e){"
        "overflowCaught=e instanceof InternalError} overflowCaught", 1);
    eval_int(ctx, "holder.f(2,3)", 8);
    test_tail(ctx, "(function(){return f4(1,2,3,4)})", 0, 10);
    test_tail(ctx, "(function(){return holder.f(2,3)})", 1, 8);
    JS_FreeContext(other);
    JS_FreeContext(ctx);
    JS_FreeRuntime(rt);
    printf("asm JS calls: %u checks, C ordinary-bytecode fallbacks=%u, polls=%u\n",
           checks, js_asm_test_c_bytecode_calls, polls);
    return 0;
}
