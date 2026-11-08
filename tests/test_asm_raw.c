/* Internal raw-bytecode protocol tests. MIT license.
 * Build only with CONFIG_ASM_AARCH64 or CONFIG_ASM_INTERPRETER_TEST.
 * Includes the VM to inspect exact stack state, with no public API changes.
 */
#include "../quickjs.c"
#ifndef JS_ASM_ENABLED
#error This test requires an assembly backend or its host protocol model
#endif

static int raw_checks;
#define CHECK(c) do { if (!(c)) { \
    fprintf(stderr, "raw check failed at %s:%d: %s\n", __FILE__, __LINE__, #c); \
    abort(); } raw_checks++; } while (0)

static int run_raw(JSContext *ctx, uint8_t *code, size_t len,
                   JSValue *stack, size_t initial, JSValue *constants,
                   JSValue *locals, JSValue *args, JSAsmState *out)
{
    JSFunctionBytecode b = {0};
    JSStackFrame sf = {0};
    JSAsmState s = {0};
    int action;
    b.realm = ctx;
    b.cpool = constants;
    b.byte_code_buf = code;
    b.byte_code_len = len;
    b.func_kind = JS_FUNC_NORMAL;
    sf.cur_func = JS_UNDEFINED;
    sf.var_buf = locals;
    sf.arg_buf = args;
    s.pc = code;
    s.sp = stack + initial;
    s.caller_ctx = ctx;
    s.b = &b;
    s.sf = &sf;
    s.stack_buf = stack;
    action = js_asm_run(&s, JS_ASM_NEXT);
    /* C-private b/sf point at this scope and must not be used by the caller. */
    s.b = NULL;
    s.sf = NULL;
    *out = s;
    return action;
}

static void branch_tests(JSContext *ctx)
{
    int widths[] = {1, 2, 4};
    int ops[] = {OP_goto8, OP_goto16, OP_goto};
    int i, j, k, n;
    JSValue stack[32];
    JSAsmState s;
    for (i = 0; i < 3; i++) {
        uint8_t code[32] = {0};
        int width = widths[i], body = 1 + width, back = body + 2;
        code[0] = ops[i];
        for (j = 0; j < width; j++)
            code[1 + j] = (back - 1) >> (8 * j);
        code[body] = OP_push_1;
        code[body + 1] = OP_return;
        code[back] = ops[i];
        for (j = 0; j < width; j++)
            code[back + 1 + j] = ((uint32_t)(body - back - 1)) >> (8 * j);
        CHECK(run_raw(ctx, code, back + 1 + width, stack, 0, NULL, NULL, NULL, &s) == JS_ASM_DONE);
        CHECK(JS_VALUE_GET_INT(s.result) == 1);
        CHECK(s.pc == code + body + 2 && s.sp == stack);
    }
    /* Both outcomes, both widths, both predicates, and slow ToBoolean types. */
    for (i = 0; i < 2; i++) for (j = 0; j < 2; j++) for (k = 0; k < 6; k++) {
        uint8_t code[16] = {0};
        int width = i ? 4 : 1, expected;
        code[0] = i ? (j ? OP_if_true : OP_if_false) : (j ? OP_if_true8 : OP_if_false8);
        code[1] = width + 2;
        code[width + 1] = OP_push_0;
        code[width + 2] = OP_return;
        code[width + 3] = OP_push_1;
        code[width + 4] = OP_return;
        switch (k) {
        case 0: stack[0] = JS_FALSE; expected = 0; break;
        case 1: stack[0] = JS_TRUE; expected = 1; break;
        case 2: stack[0] = JS_NULL; expected = 0; break;
        case 3: stack[0] = JS_NewString(ctx, ""); expected = 0; break;
        case 4: stack[0] = JS_NewString(ctx, "value"); expected = 1; break;
        default: stack[0] = JS_NewObject(ctx); expected = 1; break;
        }
        CHECK(run_raw(ctx, code, width + 5, stack, 1, NULL, NULL, NULL, &s) == JS_ASM_DONE);
        CHECK(JS_VALUE_GET_INT(s.result) == (j ? expected : !expected));
        CHECK(s.sp == stack);
    }
    {
        uint8_t code[] = {OP_gosub, 6, 0, 0, 0, OP_push_7, OP_return, OP_nop, OP_ret};
        CHECK(run_raw(ctx, code, sizeof(code), stack, 0, NULL, NULL, NULL, &s) == JS_ASM_DONE);
        CHECK(JS_VALUE_GET_INT(s.result) == 7 && s.sp == stack);
    }
    {
        uint8_t code[] = {OP_catch, 6, 0, 0, 0, OP_push_7, OP_throw, OP_drop, OP_push_1, OP_return};
        CHECK(run_raw(ctx, code, sizeof(code), stack, 0, NULL, NULL, NULL, &s) == JS_ASM_DONE);
        CHECK(JS_VALUE_GET_INT(s.result) == 1 && s.sp == stack);
    }
    /* Invalid opcode bytes and invalid ret values must reach the unwind stub. */
    for (n = 0; n < 8; n++) {
        uint8_t code[] = {OP_invalid};
        code[0] = n ? 249 + n : OP_invalid;
        if (n == 7) {
            code[0] = OP_ret;
            stack[0] = JS_NewInt32(ctx, -1);
        }
        CHECK(run_raw(ctx, code, sizeof(code), stack, n == 7, NULL, NULL, NULL, &s) == JS_ASM_DONE);
        CHECK(JS_IsException(s.result));
        JS_FreeValue(ctx, JS_GetException(ctx));
    }
    /* Cached dispatch can reach an invalid byte after owning a top value.
     * The cold stub must recover that byte and release the materialized top. */
    for (i = 0; i < 2; i++) for (j = 0; j < 2; j++) {
        uint8_t code[] = {OP_push_const8, 0, j ? 255 : OP_invalid};
        JSValue constant = i ? JS_NewString(ctx, "cached-invalid") : JS_NewInt32(ctx, 1);
        CHECK(run_raw(ctx, code, sizeof(code), stack, 0, &constant, NULL, NULL, &s) == JS_ASM_DONE);
        CHECK(JS_IsException(s.result) && s.sp == stack && s.pc == code + sizeof(code));
        JSValue error = JS_GetException(ctx);
        const char *message = JS_ToCString(ctx, error);
        char expected[32];
        snprintf(expected, sizeof(expected), "opcode=0x%02x", code[2]);
        CHECK(message && strstr(message, expected));
        JS_FreeCString(ctx, message);
        JS_FreeValue(ctx, error);
        if (i) CHECK(__js_rc(JS_VALUE_GET_PTR(constant))->ref_count == 1);
        JS_FreeValue(ctx, constant);
    }
    {
        uint8_t code[] = {OP_ret};
        stack[0] = JS_NewString(ctx, "not a return address");
        CHECK(run_raw(ctx, code, sizeof(code), stack, 1, NULL, NULL, NULL, &s) == JS_ASM_DONE);
        CHECK(JS_IsException(s.result));
        JS_FreeValue(ctx, JS_GetException(ctx));
    }
}

static void native_value_tests(JSContext *ctx)
{
    JSValue stack[32], locals[4], args[4], pool[2];
    JSAsmState s;
    int i;
    uint8_t code[8];
    for (i = -1; i <= 7; i++) {
        code[0] = OP_push_0 + i;
        code[1] = OP_return;
        CHECK(run_raw(ctx, code, 2, stack, 0, NULL, NULL, NULL, &s) == JS_ASM_DONE);
        CHECK(JS_VALUE_GET_TAG(s.result) == JS_TAG_INT && JS_VALUE_GET_INT(s.result) == i);
    }
    {
        uint8_t values[] = {OP_push_i8, 0x80, OP_return};
        run_raw(ctx, values, sizeof(values), stack, 0, NULL, NULL, NULL, &s);
        CHECK(JS_VALUE_GET_INT(s.result) == -128);
    }
    {
        uint8_t values[] = {OP_push_i16, 0x00, 0x80, OP_return};
        run_raw(ctx, values, sizeof(values), stack, 0, NULL, NULL, NULL, &s);
        CHECK(JS_VALUE_GET_INT(s.result) == -32768);
    }
    {
        uint8_t values[] = {OP_push_i32, 0x00, 0x00, 0x00, 0x80, OP_return};
        run_raw(ctx, values, sizeof(values), stack, 0, NULL, NULL, NULL, &s);
        CHECK(JS_VALUE_GET_INT(s.result) == INT32_MIN);
    }
    {
        uint8_t values[] = {OP_push_bigint_i32, 0xf9, 0xff, 0xff, 0xff, OP_return};
        run_raw(ctx, values, sizeof(values), stack, 0, NULL, NULL, NULL, &s);
        CHECK(JS_VALUE_GET_TAG(s.result) == JS_TAG_SHORT_BIG_INT);
        CHECK(JS_VALUE_GET_SHORT_BIG_INT(s.result) == -7);
    }
    pool[0] = JS_NewObject(ctx);
    CHECK((char *)__js_rc(JS_VALUE_GET_PTR(pool[0])) == (char *)JS_VALUE_GET_PTR(pool[0]) - 4);
    for (i = 0; i < 4; i++) locals[i] = args[i] = JS_NewInt32(ctx, i + 10);
    for (i = 0; i < 4; i++) {
        code[0] = OP_get_loc0 + i;
        code[1] = OP_return;
        run_raw(ctx, code, 2, stack, 0, pool, locals, args, &s);
        CHECK(JS_VALUE_GET_INT(s.result) == i + 10);
        code[0] = OP_get_arg0 + i;
        run_raw(ctx, code, 2, stack, 0, pool, locals, args, &s);
        CHECK(JS_VALUE_GET_INT(s.result) == i + 10);
    }
    {
        uint8_t values[] = {OP_push_const8, 0, OP_dup, OP_return};
        run_raw(ctx, values, sizeof(values), stack, 0, pool, locals, args, &s);
        CHECK(JS_VALUE_GET_PTR(s.result) == JS_VALUE_GET_PTR(pool[0]));
        CHECK(__js_rc(JS_VALUE_GET_PTR(pool[0]))->ref_count == 3);
        JS_FreeValue(ctx, s.result);
        JS_FreeValue(ctx, stack[0]);
    }
    {
        uint8_t values[] = {OP_push_const, 0, 0, 0, 0, OP_return};
        run_raw(ctx, values, sizeof(values), stack, 0, pool, locals, args, &s);
        CHECK(JS_VALUE_GET_PTR(s.result) == JS_VALUE_GET_PTR(pool[0]));
        CHECK(__js_rc(JS_VALUE_GET_PTR(pool[0]))->ref_count == 2);
        JS_FreeValue(ctx, s.result);
    }
    {
        uint8_t values[] = {OP_get_loc, 2, 0, OP_return};
        run_raw(ctx, values, sizeof(values), stack, 0, pool, locals, args, &s);
        CHECK(JS_VALUE_GET_INT(s.result) == 12);
    }
    JS_FreeValue(ctx, pool[0]);
    {
        int ops[] = {OP_swap, OP_swap2, OP_perm3, OP_rot3l, OP_rot3r};
        int expect[][4] = {{1, 2, 4, 3}, {3, 4, 1, 2}, {1, 3, 2, 4}, {1, 3, 4, 2}, {1, 4, 2, 3}};
        int j;
        for (i = 0; i < 5; i++) {
            for (j = 0; j < 4; j++) stack[j] = JS_NewInt32(ctx, j + 1);
            code[0] = ops[i]; code[1] = OP_return;
            run_raw(ctx, code, 2, stack, 4, NULL, NULL, NULL, &s);
            for (j = 0; j < 3; j++) CHECK(JS_VALUE_GET_INT(stack[j]) == expect[i][j]);
            CHECK(JS_VALUE_GET_INT(s.result) == expect[i][3]);
        }
    }
}

int main(void)
{
    JSRuntime *rt = JS_NewRuntime();
    JSContext *ctx = JS_NewContext(rt);
    CHECK(rt && ctx);
    branch_tests(ctx);
    native_value_tests(ctx);
    JS_FreeContext(ctx);
    JS_FreeRuntime(rt);
    printf("raw bytecode: %d checks passed (%s)\n", raw_checks,
#ifdef CONFIG_ASM_INTERPRETER_TEST
           "host reference, NOT AArch64 execution"
#else
           "AArch64 backend"
#endif
    );
    return 0;
}
