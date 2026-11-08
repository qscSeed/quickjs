/*
 * Public-API interrupt, native reentry and stack-limit integration tests.
 * Link against the same QuickJS objects and JSValue configuration as the
 * interpreter under test. No internal runtime or bytecode layout is assumed.
 * A test runner should apply a timeout: broken interrupt polling can hang.
 */
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#include "../quickjs.h"

typedef struct TestState {
    unsigned interrupt_calls;
    unsigned interrupt_after;
    unsigned native_calls;
} TestState;

static unsigned check_count;
static unsigned failure_count;

static void check(int condition, const char *message)
{
    check_count++;
    if (!condition) {
        fprintf(stderr, "FAIL: %s\n", message);
        failure_count++;
    }
}

static void dump_exception(JSContext *ctx)
{
    JSValue error = JS_GetException(ctx);
    const char *message = JS_ToCString(ctx, error);
    fprintf(stderr, "unexpected exception: %s\n",
            message ? message : "<unable to stringify>");
    if (message)
        JS_FreeCString(ctx, message);
    JS_FreeValue(ctx, error);
}

static JSValue eval_source(JSContext *ctx, const char *source)
{
    return JS_Eval(ctx, source, strlen(source), "<asm-interrupt-test>",
                   JS_EVAL_TYPE_GLOBAL);
}

static void eval_int(JSContext *ctx, const char *source, int32_t expected,
                     const char *message)
{
    JSValue result = eval_source(ctx, source);
    int32_t actual = 0;
    int failed = JS_IsException(result);

    if (!failed)
        failed = JS_ToInt32(ctx, &actual, result) < 0;
    if (failed)
        dump_exception(ctx);
    check(!failed && actual == expected, message);
    JS_FreeValue(ctx, result);
}

static void expect_exception(JSContext *ctx, const char *source,
                             const char *expected_message)
{
    JSValue result = eval_source(ctx, source);
    int is_exception = JS_IsException(result);

    check(is_exception, "evaluation must throw");
    if (is_exception) {
        JSValue error = JS_GetException(ctx);
        const char *message = JS_ToCString(ctx, error);
        check(JS_IsError(ctx, error), "exception must be an Error object");
        check(message && strstr(message, expected_message),
              expected_message);
        if (message)
            JS_FreeCString(ctx, message);
        JS_FreeValue(ctx, error);
    }
    JS_FreeValue(ctx, result);
}

static int interrupt_handler(JSRuntime *rt, void *opaque)
{
    TestState *state = opaque;
    (void)rt;
    state->interrupt_calls++;
    return state->interrupt_calls >= state->interrupt_after;
}

/* Returning JS_EXCEPTION unchanged must preserve an uncatchable interrupt
   across every native/JS boundary. Successful returns transfer ownership. */
static JSValue native_eval(JSContext *ctx, JSValueConst this_val,
                           int argc, JSValueConst *argv)
{
    TestState *state = JS_GetContextOpaque(ctx);
    const char *source;
    JSValue result;
    (void)this_val;

    if (argc < 1)
        return JS_ThrowTypeError(ctx, "nativeEval needs source text");
    source = JS_ToCString(ctx, argv[0]);
    if (!source)
        return JS_EXCEPTION;
    state->native_calls++;
    result = eval_source(ctx, source);
    JS_FreeCString(ctx, source);
    return result;
}

static void test_interrupt(JSRuntime *rt, JSContext *ctx, TestState *state)
{
    unsigned calls;

    eval_int(ctx, "var caught = 0, finalized = 0, after = 0; 0", 0,
             "initialize interrupt sentinels");
    state->interrupt_calls = 0;
    state->interrupt_after = 3;
    JS_SetInterruptHandler(rt, interrupt_handler, state);
    expect_exception(ctx,
        "try { for (;;) {} }"
        "catch (e) { caught++; }"
        "finally { finalized++; }"
        "after++;",
        "interrupted");
    JS_SetInterruptHandler(rt, NULL, NULL);
    check(state->interrupt_calls == state->interrupt_after,
          "interrupt handler reached its polling budget");
    eval_int(ctx, "caught", 0, "interrupt bypasses catch");
    eval_int(ctx, "finalized", 0, "interrupt bypasses finally");
    eval_int(ctx, "after", 0, "interrupt stops subsequent statements");
    eval_int(ctx, "6 * 7", 42, "context reusable after interrupt");
    calls = state->interrupt_calls;
    eval_int(ctx,
        "(function() { var sum = 0;"
        " for (var i = 0; i < 50000; i++) sum += i;"
        " return sum; })()",
        1249975000, "long loop completes with handler disabled");
    check(state->interrupt_calls == calls,
          "disabled handler is not called");
    /* A later ordinary throw must once again be catchable. */
    eval_int(ctx,
        "(function() { try { throw 37; } catch (e) { return e; } })()",
        37, "ordinary exceptions remain catchable after interrupt");
    puts("ok interrupt and context reuse");
}

static void test_native_reentry(JSRuntime *rt, JSContext *ctx, TestState *state)
{
    unsigned calls;

    eval_int(ctx,
        "function bounce(n) {"
        " if (n === 0) return 17;"
        " return nativeEval('bounce(' + (n - 1) + ')') + 1;"
        "}"
        "bounce(6)",
        23, "nested native eval returns through every frame");
    check(state->native_calls == 6, "nested native callback count");
    eval_int(ctx,
        "var nativeMarker = {};"
        "(function() {"
        " try { nativeEval('throw nativeMarker'); }"
        " catch (e) { return e === nativeMarker ? 1 : 0; }"
        "})()",
        1, "ordinary exception identity crosses native eval");
    eval_int(ctx, "var nestedCaught = 0, nestedAfter = 0; 0", 0,
             "initialize nested interrupt sentinels");
    calls = state->native_calls;
    state->interrupt_calls = 0;
    state->interrupt_after = 3;
    JS_SetInterruptHandler(rt, interrupt_handler, state);
    expect_exception(ctx,
        "try {"
        " nativeEval(\"try { nativeEval('while (true) {}'); }\" +"
        "            \"catch (e) { nestedCaught += 10; }\");"
        "} catch (e) { nestedCaught += 100; }"
        "nestedAfter++;",
        "interrupted");
    JS_SetInterruptHandler(rt, NULL, NULL);
    check(state->native_calls == calls + 2,
          "interrupt occurred inside two native eval callbacks");
    check(state->interrupt_calls == state->interrupt_after,
          "nested interrupt handler reached its polling budget");
    eval_int(ctx, "nestedCaught", 0,
             "interrupt remains uncatchable across native eval frames");
    eval_int(ctx, "nestedAfter", 0,
             "nested interrupt stops outer statements");
    eval_int(ctx, "nativeEval('20 + 22')", 42,
             "native eval reusable after nested interrupt");
    puts("ok nested native eval and interrupt propagation");
}

static void test_stack_limit(JSRuntime *rt, JSContext *ctx)
{
    JS_SetMaxStackSize(rt, 128 * 1024);
    expect_exception(ctx,
        "function recurseForever(n) { return 1 + recurseForever(n + 1); }"
        "recurseForever(0)",
        "stack overflow");
    eval_int(ctx, "21 * 2", 42, "context reusable after stack overflow");
    eval_int(ctx,
        "(function() {"
        " try { recurseForever(0); }"
        " catch (e) { return /stack overflow/.test(String(e)) ? 1 : 0; }"
        "})()",
        1, "stack overflow is catchable");
    /* Native callbacks recursively reenter JS until the same public stack
       limit stops them. Do not assert an architecture-dependent depth. */
    expect_exception(ctx,
        "function nativeRecurseForever() {"
        " return nativeEval('nativeRecurseForever()');"
        "}"
        "nativeRecurseForever()",
        "stack overflow");
    eval_int(ctx, "nativeEval('40 + 2')", 42,
             "native eval reusable after recursive stack overflow");
    puts("ok JavaScript and native reentry stack limits");
}

int main(void)
{
    TestState state = { 0, 0, 0 };
    JSRuntime *rt = JS_NewRuntime();
    JSContext *ctx;
    JSValue global;
    int property_result;

    if (!rt) {
        fprintf(stderr, "cannot create QuickJS runtime\n");
        return 1;
    }
    ctx = JS_NewContext(rt);
    if (!ctx) {
        fprintf(stderr, "cannot create QuickJS context\n");
        JS_FreeRuntime(rt);
        return 1;
    }
    JS_SetContextOpaque(ctx, &state);
    global = JS_GetGlobalObject(ctx);
    property_result = JS_SetPropertyStr(ctx, global, "nativeEval",
        JS_NewCFunction(ctx, native_eval, "nativeEval", 1));
    JS_FreeValue(ctx, global);
    check(property_result >= 0, "install native callback");
    if (property_result >= 0) {
        test_interrupt(rt, ctx, &state);
        test_native_reentry(rt, ctx, &state);
        test_stack_limit(rt, ctx);
    } else {
        dump_exception(ctx);
    }
    JS_SetInterruptHandler(rt, NULL, NULL);
    JS_SetContextOpaque(ctx, NULL);
    JS_FreeContext(ctx);
    JS_FreeRuntime(rt);
    if (failure_count) {
        fprintf(stderr, "asm interrupt integration: %u of %u checks failed\n",
                failure_count, check_count);
        return 1;
    }
    printf("asm interrupt integration: %u checks passed\n", check_count);
    return 0;
}
