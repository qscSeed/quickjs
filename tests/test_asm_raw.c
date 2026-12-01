/* Internal raw-bytecode protocol tests. MIT license.
 * Build only with CONFIG_ASM_AARCH64 or CONFIG_ASM_INTERPRETER_TEST.
 * Includes the VM to inspect exact stack state, with no public API changes.
 */
#include "../quickjs.c"
#if defined(__unix__) || defined(__APPLE__)
#include <sys/mman.h>
#include <unistd.h>
#endif
#ifndef JS_ASM_ENABLED
#error This test requires an assembly backend or its host protocol model
#endif

static int raw_checks;
#define CHECK(c) do { if (!(c)) { \
    fprintf(stderr, "raw check failed at %s:%d: %s\n", __FILE__, __LINE__, #c); \
    abort(); } raw_checks++; } while (0)

static int run_raw_refs(JSContext *ctx, uint8_t *code, size_t len,
                   JSValue *stack, size_t initial, JSValue *constants,
                   JSValue *locals, JSValue *args, JSVarRef **refs, JSAsmState *out)
{
    JSFunctionBytecode b = {0};
    JSStackFrame sf = {0};
    JSAsmState s = {0};
    struct { JSFunctionCpoolHeader header; JSValue values[300]; } pool = {0};
    int action;
    b.realm = ctx;
    /* Synthetic bytecode obeys the same prefix ABI. Copy only constants the
     * stream actually names; original caller values remain borrowed. */
    _Static_assert(offsetof(__typeof__(pool), values) == sizeof(JSFunctionCpoolHeader), "raw cpool prefix");
    b.cpool = pool.values;
    for (size_t pc = 0; pc < len;) {
        unsigned op = code[pc], index = UINT_MAX;
        if (op >= OP_COUNT || !short_opcode_info(op).size || short_opcode_info(op).size > len - pc)
            break;
        if (op == OP_push_const8 || op == OP_fclosure8) index = code[pc + 1];
        else if (op == OP_push_const || op == OP_fclosure) index = get_u32(code + pc + 1);
        if (index != UINT_MAX) {
            CHECK(constants && index < countof(pool.values));
            pool.values[index] = constants[index];
            b.cpool_count = max_int(b.cpool_count, index + 1);
        }
        pc += short_opcode_info(op).size;
    }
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
    s.var_refs = refs;
    action = js_asm_run(&s, JS_ASM_NEXT);
    js_ic_feedback_free(ctx->rt, js_ic_feedback(&b));
    /* C-private b/sf point at this scope and must not be used by the caller. */
    s.b = NULL;
    s.sf = NULL;
    *out = s;
    return action;
}

static int run_raw(JSContext *ctx, uint8_t *code, size_t len,
                   JSValue *stack, size_t initial, JSValue *constants,
                   JSValue *locals, JSValue *args, JSAsmState *out)
{
    return run_raw_refs(ctx, code, len, stack, initial, constants, locals, args, NULL, out);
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

static void check_numeric_value(JSValue actual, JSValue expected)
{
    CHECK(JS_VALUE_GET_TAG(actual) == JS_VALUE_GET_TAG(expected));
    if (JS_VALUE_GET_TAG(expected) == JS_TAG_INT) {
        CHECK(JS_VALUE_GET_INT(actual) == JS_VALUE_GET_INT(expected));
    } else {
        union { double d; uint64_t u; } a, b;
        a.d = JS_VALUE_GET_FLOAT64(actual);
        b.d = JS_VALUE_GET_FLOAT64(expected);
        CHECK((isnan(a.d) && isnan(b.d)) || a.u == b.u);
    }
}

/* Post-update preserves the coerced old operand below the updated value.
 * Prime a poisoned slot through get_arg0 to test a register-top predecessor. */
static void post_update_storage_tests(JSContext *ctx)
{
    const int32_t values[] = {0, -1, 1, 31, INT32_MIN, INT32_MAX};
    for (int decrement = 0; decrement < 2; decrement++)
    for (int cached = 0; cached < 2; cached++)
    for (int old_result = 0; old_result < 2; old_result++)
    for (unsigned i = 0; i < countof(values); i++) {
        JSValue args[1] = {JS_NewInt32(ctx, values[i])};
        JSValue stack[4] = {JS_NewInt32(ctx, 0x12345678), JS_UNDEFINED, JS_UNDEFINED, JS_UNDEFINED};
        int64_t updated = (int64_t)values[i] + (decrement ? -1 : 1);
        JSValue next = updated < INT32_MIN || updated > INT32_MAX ?
            __JS_NewFloat64(ctx, (double)updated) : JS_NewInt32(ctx, (int32_t)updated);
        uint8_t code[5]; int length = 0;
        JSAsmState state;
        if (cached) code[length++] = OP_get_arg0;
        else stack[0] = args[0];
        code[length++] = decrement ? OP_post_dec : OP_post_inc;
        if (old_result) code[length++] = OP_drop;
        code[length++] = OP_return;
        CHECK(run_raw(ctx, code, length, stack, !cached, NULL, NULL, args, &state) == JS_ASM_DONE);
        CHECK(state.pc == code + length);
        CHECK(state.sp == stack + !old_result);
        check_numeric_value(stack[0], args[0]);
        check_numeric_value(state.result, old_result ? args[0] : next);
    }
}

/* Compare both materialized and register-top entry against the unchanged C
 * semantic helpers. Explicit float tags also check representation, not just
 * JavaScript equality, at zero/int32 boundaries and for mixed operands. */
static void numeric_path_tests(JSContext *ctx)
{
    JSValue values[] = {
        JS_NewInt32(ctx, 0), JS_NewInt32(ctx, 1), JS_NewInt32(ctx, -1),
        JS_NewInt32(ctx, 2), JS_NewInt32(ctx, 3), JS_NewInt32(ctx, INT32_MIN),
        JS_NewInt32(ctx, INT32_MAX), __JS_NewFloat64(ctx, 0.0),
        __JS_NewFloat64(ctx, -0.0), __JS_NewFloat64(ctx, 1.0),
        __JS_NewFloat64(ctx, 0.5), __JS_NewFloat64(ctx, 1.5),
        __JS_NewFloat64(ctx, -1.5), __JS_NewFloat64(ctx, INFINITY),
        __JS_NewFloat64(ctx, -INFINITY), __JS_NewFloat64(ctx, NAN),
        __JS_NewFloat64(ctx, 2147483648.0), __JS_NewFloat64(ctx, -2147483649.0),
        __JS_NewFloat64(ctx, 0x1p-1074), __JS_NewFloat64(ctx, 0x1p1023),
        JS_TRUE, JS_FALSE, JS_NULL, JS_UNDEFINED,
    };
    JSValue stack[8], args[2], expected[2];
    JSAsmState state;
    for (unsigned i = 0; i < countof(values); i++) {
        for (unsigned j = 0; j < countof(values); j++) {
            expected[0] = values[i]; expected[1] = values[j];
            CHECK(js_binary_arith_slow(ctx, expected + 2, OP_div) == 0);
            for (int cached = 0; cached < 2; cached++) {
                uint8_t plain[] = {OP_div, OP_return};
                uint8_t regs[] = {OP_get_arg0, OP_get_arg1, OP_div, OP_return};
                stack[0] = args[0] = values[i]; stack[1] = args[1] = values[j];
                CHECK(run_raw(ctx, cached ? regs : plain,
                    cached ? sizeof(regs) : sizeof(plain), stack, cached ? 0 : 2,
                    NULL, NULL, args, &state) == JS_ASM_DONE);
                check_numeric_value(state.result, expected[0]);
            }
        }
        expected[0] = values[i];
        CHECK(js_unary_arith_slow(ctx, expected + 1, OP_neg) == 0);
        for (int cached = 0; cached < 2; cached++) {
            uint8_t plain[] = {OP_neg, OP_return};
            uint8_t regs[] = {OP_get_arg0, OP_neg, OP_return};
            stack[0] = args[0] = values[i];
            CHECK(run_raw(ctx, cached ? regs : plain,
                cached ? sizeof(regs) : sizeof(plain), stack, cached ? 0 : 1,
                NULL, NULL, args, &state) == JS_ASM_DONE);
            check_numeric_value(state.result, expected[0]);
        }
    }
}

/* Compare all three indexed opcodes and both entry modes with the unchanged
 * property service, including view offsets, signed/float representation and
 * detached-buffer fallback. Remaining receiver/key operands must stay owned. */
static void indexed_path_tests(JSContext *ctx)
{
    const char *sources[] = {
        "new Uint8ClampedArray([0,127,128,255,256])",
        "new Int8Array([-128,-1,0,1,127])",
        "new Uint8Array([0,127,128,254,255]).subarray(1)",
        "new Int16Array([-32768,-1,0,1,32767])",
        "new Uint16Array([0,32767,32768,65534,65535])",
        "new Int32Array([-2147483648,-1,0,1,2147483647])",
        "new Uint32Array([0,2147483647,2147483648,4294967294,4294967295])",
        "new Float32Array([-0,1.5,NaN,Infinity,-Infinity])",
        "new Float64Array([-0,Number.MIN_VALUE,NaN,Infinity,-Infinity])",
        "new BigInt64Array([0n,-1n,1n,9223372036854775807n])",
        "new BigUint64Array([0n,1n,9223372036854775808n,18446744073709551615n])",
        "typeof Float16Array === 'function' ? new Float16Array([-0,1.5,NaN,Infinity,-Infinity]) : new Float32Array([-0,1.5,NaN,Infinity,-Infinity])",
    };
    JSValue keys[] = { JS_NewInt32(ctx, -1), JS_NewInt32(ctx, 0),
        JS_NewInt32(ctx, 1), JS_NewInt32(ctx, 2), JS_NewInt32(ctx, 3),
        JS_NewInt32(ctx, 4), JS_NewInt32(ctx, 5), JS_NewInt32(ctx, INT32_MIN),
        __JS_NewFloat64(ctx, -0.0), JS_NewString(ctx, "1") };
    int ops[] = { OP_get_array_el, OP_get_array_el2, OP_get_array_el3 };
    for (unsigned i = 0; i < countof(sources); i++) {
        JSValue object = JS_Eval(ctx, sources[i], strlen(sources[i]),
                                 "<indexed-path>", JS_EVAL_TYPE_GLOBAL);
        CHECK(JS_IsObject(object));
        for (int detached = 0; detached < 2; detached++) {
            if (detached) {
                JSValue buffer = JS_GetPropertyStr(ctx, object, "buffer");
                CHECK(JS_IsObject(buffer));
                JS_DetachArrayBuffer(ctx, buffer);
                JS_FreeValue(ctx, buffer);
            }
            for (unsigned k = 0; k < countof(keys); k++) {
                JSValue expected = JS_GetPropertyValue(ctx, object, JS_DupValue(ctx, keys[k]));
                CHECK(!JS_IsException(expected));
                for (unsigned op = 0; op < countof(ops); op++) for (int cached = 0; cached < 2; cached++) {
                    JSValue stack[8], args[] = {object, keys[k]};
                    JSAsmState state;
                    uint8_t plain[] = {ops[op], 0, 0, 0, 0, OP_return};
                    uint8_t regs[] = {OP_get_arg0, OP_get_arg1, ops[op], 0, 0, 0, 0, OP_return};
                    if (!cached) {
                        stack[0] = JS_DupValue(ctx, object);
                        stack[1] = JS_DupValue(ctx, keys[k]);
                    }
                    CHECK(run_raw(ctx, cached ? regs : plain,
                        cached ? sizeof(regs) : sizeof(plain), stack, cached ? 0 : 2,
                        NULL, NULL, args, &state) == JS_ASM_DONE);
                    if (JS_IsUndefined(expected)) CHECK(JS_IsUndefined(state.result));
                    else if (JS_IsNumber(expected)) check_numeric_value(state.result, expected);
                    else CHECK(js_same_value(ctx, state.result, expected));
                    CHECK(state.sp == stack + op);
                    for (unsigned remaining = 0; remaining < op; remaining++)
                        JS_FreeValue(ctx, stack[remaining]);
                    JS_FreeValue(ctx, state.result);
                }
                JS_FreeValue(ctx, expected);
            }
        }
        JS_FreeValue(ctx, object);
    }
    for (unsigned k = 0; k < countof(keys); k++) JS_FreeValue(ctx, keys[k]);
}

static void truthy_path_tests(JSContext *ctx)
{
    JSValue values[] = { JS_FALSE, JS_TRUE, JS_NULL, JS_UNDEFINED,
        JS_NewInt32(ctx, 0), JS_NewInt32(ctx, -1),
        __JS_NewFloat64(ctx, 0.0), __JS_NewFloat64(ctx, -0.0),
        __JS_NewFloat64(ctx, NAN), __JS_NewFloat64(ctx, INFINITY),
        __JS_NewFloat64(ctx, -INFINITY), __JS_NewFloat64(ctx, 0x1p-1074),
        JS_NewString(ctx, ""), JS_NewString(ctx, "abc"),
        JS_NewString(ctx, "\xe4\xb8\xad\xe6\x96\x87"), JS_NewObject(ctx), JS_NewObject(ctx),
        JS_NewBigInt64(ctx, 0), JS_NewBigInt64(ctx, -1),
    };
    JS_VALUE_GET_OBJ(values[16])->is_HTMLDDA = 1;
    const char *extra[] = { "Symbol('truthy')", "1n << 100n", "-(1n << 100n)",
        "(function(){})", "new Proxy(function(){}, {})",
        "(()=>{let p=Proxy.revocable(function(){},{});p.revoke();return p.proxy})()" };
    JSValue objects[countof(values) + countof(extra) + 1];
    memcpy(objects, values, sizeof(values));
    for (unsigned i = 0; i < countof(extra); i++) {
        objects[countof(values) + i] = JS_Eval(ctx, extra[i], strlen(extra[i]),
                                             "<truthy-path>", JS_EVAL_TYPE_GLOBAL);
        CHECK(!JS_IsException(objects[countof(values) + i]));
    }
    objects[countof(objects) - 1] = js_new_string_rope(ctx,
                                      JS_NewString(ctx, "a"), JS_NewString(ctx, "b"));
    CHECK(JS_VALUE_GET_TAG(objects[countof(objects) - 1]) == JS_TAG_STRING_ROPE);
    for (int cached = 0; cached < 2; cached++) for (int field = 0; field < 3; field++) {
        int ops[] = {OP_get_length, OP_get_field, OP_get_field2};
        uint8_t code[16] = {0}; int pc = 0;
        if (cached) code[pc++] = OP_get_arg0;
        code[pc++] = ops[field];
        if (field) {
            uint32_t atom = JS_ATOM_length;
            for (int byte = 0; byte < 4; byte++) code[pc++] = atom >> (byte * 8);
        }
        put_u32(code + pc, 0); pc += 4;
        code[pc++] = OP_return;
        JSValue stack[8], args[] = {objects[countof(objects) - 1]};
        JSAsmState state;
        if (!cached) stack[0] = JS_DupValue(ctx, args[0]);
        CHECK(run_raw(ctx, code, pc, stack, cached ? 0 : 1,
                      NULL, NULL, args, &state) == JS_ASM_DONE);
        CHECK(JS_VALUE_GET_TAG(state.result) == JS_TAG_INT && JS_VALUE_GET_INT(state.result) == 2);
        CHECK(state.sp == stack + (field == 2));
        if (field == 2) JS_FreeValue(ctx, stack[0]);
    }
    for (unsigned i = 0; i < countof(objects); i++) {
        int truth = JS_ToBool(ctx, objects[i]);
        JSValue args[] = {objects[i]};
        for (int cached = 0; cached < 2; cached++) {
            for (int wide = 0; wide < 2; wide++) for (int invert = 0; invert < 2; invert++) {
                uint8_t code[16] = {0};
                int pc = 0, width = wide ? 4 : 1;
                if (cached) code[pc++] = OP_get_arg0;
                code[pc++] = wide ? (invert ? OP_if_false : OP_if_true)
                                  : (invert ? OP_if_false8 : OP_if_true8);
                code[pc] = width + 2; pc += width;
                code[pc++] = OP_push_0; code[pc++] = OP_return;
                code[pc++] = OP_push_1; code[pc++] = OP_return;
                JSValue stack[8]; JSAsmState state;
                if (!cached) stack[0] = JS_DupValue(ctx, objects[i]);
                CHECK(run_raw(ctx, code, pc, stack, cached ? 0 : 1,
                              NULL, NULL, args, &state) == JS_ASM_DONE);
                CHECK(JS_VALUE_GET_TAG(state.result) == JS_TAG_INT &&
                      JS_VALUE_GET_INT(state.result) == (invert ? !truth : truth));
                CHECK(state.sp == stack);
            }
            uint8_t plain[] = {OP_lnot, OP_return};
            uint8_t regs[] = {OP_get_arg0, OP_lnot, OP_return};
            JSValue stack[8]; JSAsmState state;
            if (!cached) stack[0] = JS_DupValue(ctx, objects[i]);
            CHECK(run_raw(ctx, cached ? regs : plain,
                          cached ? sizeof(regs) : sizeof(plain), stack, cached ? 0 : 1,
                          NULL, NULL, args, &state) == JS_ASM_DONE);
            CHECK(JS_VALUE_GET_TAG(state.result) == JS_TAG_BOOL && JS_VALUE_GET_BOOL(state.result) == !truth);
            int is_hdd = JS_IsObject(objects[i]) && JS_VALUE_GET_OBJ(objects[i])->is_HTMLDDA;
            int predicates[] = {OP_is_undefined_or_null, OP_is_undefined, OP_is_null,
                                OP_typeof_is_undefined, OP_typeof_is_function};
            int expected[] = {JS_IsUndefined(objects[i]) || JS_IsNull(objects[i]),
                              JS_IsUndefined(objects[i]), JS_IsNull(objects[i]),
                              JS_IsUndefined(objects[i]) || is_hdd,
                              !is_hdd && JS_IsFunction(ctx, objects[i])};
            for (unsigned pred = 0; pred < countof(predicates); pred++) {
                uint8_t code[4]; int pc = 0;
                if (cached) code[pc++] = OP_get_arg0;
                code[pc++] = predicates[pred]; code[pc++] = OP_return;
                if (!cached) stack[0] = JS_DupValue(ctx, objects[i]);
                CHECK(run_raw(ctx, code, pc, stack, cached ? 0 : 1,
                              NULL, NULL, args, &state) == JS_ASM_DONE);
                CHECK(JS_VALUE_GET_TAG(state.result) == JS_TAG_BOOL && JS_VALUE_GET_BOOL(state.result) == expected[pred]);
                CHECK(state.sp == stack && state.pc == code + pc);
            }
        }
        JS_FreeValue(ctx, objects[i]);
    }
}

static void cached_store_tests(JSContext *ctx)
{
    JSValue values[] = { JS_NewInt32(ctx, 17), __JS_NewFloat64(ctx, -0.0),
        __JS_NewFloat64(ctx, NAN), JS_NewString(ctx, "store"), JS_NewObject(ctx) };
    for (unsigned old = 0; old < countof(values); old++) {
        for (unsigned next = 0; next < countof(values); next++) for (int cached = 0; cached < 2; cached++) {
            JSValue array = JS_NewArray(ctx);
            CHECK(JS_SetPropertyUint32(ctx, array, 0, JS_DupValue(ctx, values[old])) >= 0);
            JSValue args[] = {array, JS_NewInt32(ctx, 0), values[next]}, stack[8];
            JSAsmState state;
            uint8_t plain[] = {OP_put_array_el, 0, 0, 0, 0, OP_return_undef};
            uint8_t regs[] = {OP_get_arg0, OP_get_arg1, OP_get_arg2, OP_put_array_el, 0, 0, 0, 0, OP_return_undef};
            if (!cached) {
                stack[0] = JS_DupValue(ctx, array);
                stack[1] = args[1]; stack[2] = JS_DupValue(ctx, args[2]);
            }
            CHECK(run_raw(ctx, cached ? regs : plain,
                          cached ? sizeof(regs) : sizeof(plain), stack, cached ? 0 : 3,
                          NULL, NULL, args, &state) == JS_ASM_DONE);
            CHECK(state.sp == stack && JS_IsUndefined(state.result));
            JSValue actual = JS_GetPropertyUint32(ctx, array, 0);
            if (JS_VALUE_GET_TAG(values[next]) < 0) {
                CHECK(JS_VALUE_GET_TAG(actual) == JS_VALUE_GET_TAG(values[next]));
                CHECK(JS_VALUE_GET_PTR(actual) == JS_VALUE_GET_PTR(values[next]));
            } else check_numeric_value(actual, values[next]);
            JS_FreeValue(ctx, actual);
            JS_FreeValue(ctx, array);
        }
    }
    for (unsigned i = 0; i < countof(values); i++) JS_FreeValue(ctx, values[i]);
}


typedef struct FrameCase {
    int opcode, bank, width, fixed, keep;
} FrameCase;

static int frame_operand(uint8_t *code, int *pc, const FrameCase *test)
{
    int index = test->width ? (test->width == 1 ? 255 : 259) : test->fixed;
    code[(*pc)++] = test->opcode;
    for (int i = 0; i < test->width; i++) code[(*pc)++] = (uint32_t)index >> (8 * i);
    return index;
}


/* Same bytecode sequences under direct/guard-miss, forward/backward and
   hot/expired branch budgets. An owned prefix must survive every path. */
static void captured_branch_tests(JSContext *ctx)
{
    const FrameCase variants[] = {
        {OP_get_var_ref,2,2}, {OP_get_var_ref0,2,0,0}, {OP_get_var_ref1,2,0,1},
        {OP_get_var_ref2,2,0,2}, {OP_get_var_ref3,2,0,3}, {OP_get_var_ref_check,2,2}
    };
    const int values[] = {INT32_MIN,-1,0,1,INT32_MAX};
    int saved_counter=ctx->interrupt_counter;
    JSValue prefix=JS_NewObject(ctx);
    for(unsigned v=0;v<countof(variants);v++) for(int back=0;back<2;back++)
    for(int poll=0;poll<2;poll++) for(int pattern=0;pattern<3;pattern++)
    for(unsigned a=0;a<countof(values);a++) for(unsigned b=0;b<countof(values);b++) {
        uint8_t code[32];int pc=0;
        if(back){code[pc++]=OP_goto8;code[pc++]=3;code[pc++]=OP_push_2;code[pc++]=OP_return;}
        code[pc++]=OP_push_const8;code[pc++]=0;
        int index=frame_operand(code,&pc,&variants[v]);
        code[pc++]=pattern==1?OP_lt:OP_lte;
        code[pc++]=pattern==2?OP_if_true8:OP_if_false8;
        int branch_operand=pc;code[pc++]=back?(uint8_t)(2-branch_operand):3;
        code[pc++]=OP_push_1;code[pc++]=OP_return;
        if(!back){code[pc++]=OP_push_2;code[pc++]=OP_return;}
        JSValue pool=JS_NewInt32(ctx,values[a]),captured=JS_NewInt32(ctx,values[b]);
        JSVarRef ref={0},*refs[300]={0};ref.pvalue=&captured;refs[index]=&ref;
        JSValue stack[8]={JS_DupValue(ctx,prefix)};JSAsmState state;
        ctx->interrupt_counter=poll?1+back:1000;
        CHECK(run_raw_refs(ctx,code,pc,stack,1,&pool,NULL,NULL,refs,&state)==JS_ASM_DONE);
        int condition=pattern==1?values[a]<values[b]:values[a]<=values[b];
        int taken=pattern==2?condition:!condition;
        CHECK(JS_VALUE_GET_TAG(state.result)==JS_TAG_INT&&JS_VALUE_GET_INT(state.result)==(taken?2:1));
        int end=back&&taken?4:!back&&!taken?pc-2:pc;
        CHECK(state.sp==stack+1&&state.pc==code+end);
        CHECK(JS_VALUE_GET_PTR(stack[0])==JS_VALUE_GET_PTR(prefix));
        CHECK(__js_rc(JS_VALUE_GET_PTR(prefix))->ref_count==2);
        CHECK(ctx->interrupt_counter==(poll?JS_INTERRUPT_COUNTER_INIT:1000-1-back));
        JS_FreeValue(ctx,state.result);JS_FreeValue(ctx,stack[0]);
    }
#if defined(__unix__) || defined(__APPLE__)
    /* A failed first/second lookahead may not fetch the byte after RETURN. */
    size_t page=sysconf(_SC_PAGESIZE);
    uint8_t *mapping=mmap(NULL,page*2,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANON,-1,0);
    CHECK(mapping!=MAP_FAILED&&mprotect(mapping+page,page,PROT_NONE)==0);
    for(unsigned v=0;v<countof(variants);v++) for(int compare=0;compare<2;compare++) {
        uint8_t local[16];int n=0;local[n++]=OP_push_const8;local[n++]=0;
        int index=frame_operand(local,&n,&variants[v]);
        if(compare)local[n++]=OP_lte;
        local[n++]=OP_return;
        uint8_t *code=mapping+page-n;memcpy(code,local,n);
        JSValue pool=JS_NewInt32(ctx,1),captured=JS_NewInt32(ctx,2),stack[8];
        JSVarRef ref={0},*refs[300]={0};ref.pvalue=&captured;refs[index]=&ref;
        JSAsmState state;ctx->interrupt_counter=1000;
        CHECK(run_raw_refs(ctx,code,n,stack,0,&pool,NULL,NULL,refs,&state)==JS_ASM_DONE);
        CHECK(state.pc==code+n&&state.sp==stack+!compare);
        CHECK(compare?JS_IsBool(state.result)&&JS_VALUE_GET_BOOL(state.result):JS_VALUE_GET_INT(state.result)==2);
        if(!compare)CHECK(JS_VALUE_GET_INT(stack[0])==1);
        JS_FreeValue(ctx,state.result);
    }
    CHECK(munmap(mapping,page*2)==0);
#endif
    JS_FreeValue(ctx,prefix);ctx->interrupt_counter=saved_counter;
}

static void frame_load_tests(JSContext *ctx)
{
    const FrameCase cases[] = {
        {OP_get_loc,0,2}, {OP_get_loc8,0,1},
        {OP_get_loc0,0,0,0}, {OP_get_loc1,0,0,1}, {OP_get_loc2,0,0,2}, {OP_get_loc3,0,0,3},
        {OP_get_arg,1,2}, {OP_get_arg0,1,0,0}, {OP_get_arg1,1,0,1}, {OP_get_arg2,1,0,2}, {OP_get_arg3,1,0,3},
        {OP_get_var_ref,2,2}, {OP_get_var_ref0,2,0,0}, {OP_get_var_ref1,2,0,1},
        {OP_get_var_ref2,2,0,2}, {OP_get_var_ref3,2,0,3},
        {OP_push_const,3,4}, {OP_push_const8,3,1}
    };
    for (unsigned c = 0; c < countof(cases); c++) for (int cached = 0; cached < 2; cached++) {
        JSValue slots[300], pool[300], stack[8];
        JSVarRef refs[300] = {0}, *pointers[300];
        JSAsmState state;
        uint8_t code[16]; int pc = 0;
        for (int i = 0; i < 300; i++) { slots[i] = pool[i] = JS_UNDEFINED; pointers[i] = &refs[i]; refs[i].pvalue = &slots[i]; }
        pool[0] = JS_NewObject(ctx);
        if (cached) { code[pc++] = OP_push_const8; code[pc++] = 0; }
        int index = frame_operand(code, &pc, &cases[c]);
        JSValue *source = cases[c].bank == 3 ? &pool[index] : &slots[index];
        *source = JS_NewString(ctx, "retained frame-load value");
        code[pc++] = OP_return;
        CHECK(run_raw_refs(ctx, code, pc, stack, 0, pool, slots, slots, pointers, &state) == JS_ASM_DONE);
        CHECK(state.pc == code + pc && state.sp == stack + cached);
        CHECK(JS_VALUE_GET_TAG(state.result) == JS_TAG_STRING && JS_VALUE_GET_PTR(state.result) == JS_VALUE_GET_PTR(*source));
        CHECK(__js_rc(JS_VALUE_GET_PTR(*source))->ref_count == 2);
        if (cached) {
            CHECK(JS_VALUE_GET_TAG(stack[0]) == JS_TAG_OBJECT && JS_VALUE_GET_PTR(stack[0]) == JS_VALUE_GET_PTR(pool[0]));
            CHECK(__js_rc(JS_VALUE_GET_PTR(pool[0]))->ref_count == 2);
            JS_FreeValue(ctx, stack[0]);
        }
        JS_FreeValue(ctx, state.result);
        CHECK(__js_rc(JS_VALUE_GET_PTR(*source))->ref_count == 1);
        JS_FreeValue(ctx, *source); JS_FreeValue(ctx, pool[0]);
    }
}

typedef struct FrameProbe {
    JSValue *slot; JSValue expected; int finalized;
    JSValue *vm_top; JSValue expected_top; int expected_refs;
} FrameProbe;
static JSClassID frame_probe_class;
static void frame_probe_finalizer(JSRuntime *rt, JSValue value)
{
    FrameProbe *probe = JS_GetOpaque(value, frame_probe_class);
    CHECK(probe && !probe->finalized);
    probe->finalized++;
    if (probe->slot) {
        CHECK(JS_VALUE_GET_TAG(*probe->slot) == JS_VALUE_GET_TAG(probe->expected));
        CHECK(JS_VALUE_GET_PTR(*probe->slot) == JS_VALUE_GET_PTR(probe->expected));
    }
    if (probe->vm_top) CHECK(JS_VALUE_GET_TAG(*probe->vm_top) == JS_VALUE_GET_TAG(probe->expected_top) && JS_VALUE_GET_PTR(*probe->vm_top) == JS_VALUE_GET_PTR(probe->expected_top));
    if (probe->expected_refs) CHECK(__js_rc(JS_VALUE_GET_PTR(probe->expected))->ref_count == probe->expected_refs);
#if defined(__aarch64__)
    __asm__ volatile("mov x10, #0x1234\nmov x11, #0x5678" ::: "x10", "x11");
#endif
    (void)rt;
}

static void stack_transform_tests(JSContext *ctx)
{
    /* Expected layouts use bottom-to-top source indexes from opcode comments,
     * independently of the compiler's top-relative ownership maps. */
    const struct { int op, inputs, outputs; int from[6]; } cases[] = {
        {OP_nop,1,1,{0}}, {OP_drop,1,0,{0}}, {OP_nip,2,1,{1}}, {OP_nip1,3,2,{1,2}},
        {OP_dup,1,2,{0,0}}, {OP_dup1,2,3,{0,0,1}}, {OP_dup2,2,4,{0,1,0,1}},
        {OP_dup3,3,6,{0,1,2,0,1,2}}, {OP_insert2,2,3,{1,0,1}},
        {OP_insert3,3,4,{2,0,1,2}}, {OP_insert4,4,5,{3,0,1,2,3}},
        {OP_perm3,3,3,{1,0,2}}, {OP_perm4,4,4,{2,0,1,3}}, {OP_perm5,5,5,{3,0,1,2,4}},
        {OP_swap,2,2,{1,0}}, {OP_swap2,4,4,{2,3,0,1}},
        {OP_rot3l,3,3,{1,2,0}}, {OP_rot3r,3,3,{2,0,1}},
        {OP_rot4l,4,4,{1,2,3,0}}, {OP_rot5l,5,5,{1,2,3,4,0}},
    };
    for (unsigned c = 0; c < countof(cases); c++) for (int cached = 0; cached < 2; cached++) {
        JSValue pool[5], stack[16], args[1];
        uint8_t code[4]; int len = 0, initial = cases[c].inputs - cached;
        JSAsmState s;
        for (int i = 0; i < cases[c].inputs; i++) {
            pool[i] = JS_NewObject(ctx);
            stack[i] = i < initial ? JS_DupValue(ctx, pool[i]) : JS_NewInt32(ctx, 0x12345678);
        }
        args[0] = pool[cases[c].inputs - 1];
        if (cached) code[len++] = OP_get_arg0;
        code[len++] = cases[c].op;
        code[len++] = cases[c].outputs ? OP_return : OP_return_undef;
        CHECK(run_raw(ctx, code, len, stack, initial, NULL, NULL, args, &s) == JS_ASM_DONE);
        CHECK(s.pc == code + len);
        CHECK(s.sp == stack + (cases[c].outputs ? cases[c].outputs - 1 : 0));
        for (int i = 0; i < cases[c].outputs; i++) {
            JSValue actual = i == cases[c].outputs - 1 ? s.result : stack[i];
            CHECK(JS_VALUE_GET_TAG(actual) == JS_TAG_OBJECT);
            CHECK(JS_VALUE_GET_PTR(actual) == JS_VALUE_GET_PTR(pool[cases[c].from[i]]));
        }
        for (int i = 0; i < cases[c].inputs; i++) {
            int copies = 0;
            for (int j = 0; j < cases[c].outputs; j++) copies += cases[c].from[j] == i;
            CHECK(__js_rc(JS_VALUE_GET_PTR(pool[i]))->ref_count == 1 + copies);
        }
        for (int i = 0; i < cases[c].outputs - 1; i++) JS_FreeValue(ctx, stack[i]);
        JS_FreeValue(ctx, s.result);
        for (int i = 0; i < cases[c].inputs; i++) {
            CHECK(__js_rc(JS_VALUE_GET_PTR(pool[i]))->ref_count == 1);
            JS_FreeValue(ctx, pool[i]);
        }
    }
    /* Last-owner destruction must observe the original stack layout, even
     * with a stale reserved cached cell and clobbered caller-saved registers. */
    for (int which = 0; which < 3; which++) for (int cached = 0; cached < 2; cached++) {
        FrameProbe probe = {0};
        JSValue dead = JS_NewObjectClass(ctx, frame_probe_class), stack[8], args[1] = {JS_NewInt32(ctx, 42)};
        JS_SetOpaque(dead, &probe);
        uint8_t code[5]; int len = 0, initial;
        if (!which && cached) {
            stack[0] = dead; stack[1] = JS_NewInt32(ctx, 42); initial = 2;
            code[len++] = OP_swap;
            probe.slot = &stack[1];
        } else {
            initial = which + 1 - cached;
            stack[0] = dead;
            for (int i = 1; i < which + 1; i++) stack[i] = JS_NewInt32(ctx, 40 + i);
            if (which && !cached) stack[which] = JS_NewInt32(ctx, 42);
            if (cached) code[len++] = OP_get_arg0;
            probe.slot = &stack[0];
        }
        probe.expected = dead;
        code[len++] = which == 0 ? OP_drop : which == 1 ? OP_nip : OP_nip1;
        int outputs = which == 0 ? cached : which;
        code[len++] = outputs ? OP_return : OP_return_undef;
        JSAsmState s;
        CHECK(run_raw(ctx, code, len, stack, initial, NULL, NULL, args, &s) == JS_ASM_DONE);
        CHECK(probe.finalized == 1);
        CHECK(s.sp == stack + (outputs ? outputs - 1 : 0));
        if (outputs) CHECK(JS_VALUE_GET_TAG(s.result) == JS_TAG_INT && JS_VALUE_GET_INT(s.result) == 42);
        if (outputs == 2) CHECK(JS_VALUE_GET_INT(stack[0]) == 41);
        JS_FreeValue(ctx, s.result);
    }
}

static void control_boundary_tests(JSContext *ctx)
{
    JSValue stack[8], args[1]; JSAsmState s;
    int saved_counter = ctx->interrupt_counter;
    for (int width = 1; width <= 4; width *= 2) for (int poll = 0; poll < 2; poll++) {
        uint8_t code[10] = {OP_get_arg0, width == 1 ? OP_goto8 : width == 2 ? OP_goto16 : OP_goto};
        for (int i = 0; i < width; i++) code[2 + i] = (width + 1) >> (i * 8);
        code[2 + width] = OP_invalid; code[3 + width] = OP_return;
        args[0] = JS_NewObject(ctx); stack[0] = JS_NewInt32(ctx, 0x12345678);
        ctx->interrupt_counter = poll ? 1 : 10000;
        CHECK(run_raw(ctx, code, 4 + width, stack, 0, NULL, NULL, args, &s) == JS_ASM_DONE);
        CHECK(s.pc == code + 4 + width && s.sp == stack);
        CHECK(JS_VALUE_GET_PTR(s.result) == JS_VALUE_GET_PTR(args[0]));
        CHECK(__js_rc(JS_VALUE_GET_PTR(args[0]))->ref_count == 2);
        JS_FreeValue(ctx, s.result); JS_FreeValue(ctx, args[0]);
    }
    ctx->interrupt_counter = saved_counter;
    for (int logical = 0; logical < 2; logical++) for (int cached = 0; cached < 2; cached++) {
        FrameProbe probe = {0};
        JSValue dead = JS_NewObjectClass(ctx, frame_probe_class);
        JS_SetOpaque(dead, &probe);
        uint8_t code[12]; int len = 0, initial = 1;
        stack[0] = dead; probe.slot = &stack[0]; probe.expected = dead;
        if (cached) {
            stack[1] = JS_NewInt32(ctx, 41); initial = 2;
            code[len++] = OP_swap;
            probe.slot = logical ? &stack[1] : &stack[0];
            probe.expected = logical ? dead : JS_NewInt32(ctx, 41);
        }
        if (logical) {
            code[len++] = OP_lnot; code[len++] = OP_return;
        } else {
            code[len++] = OP_if_true8; code[len++] = 3;
            code[len++] = OP_push_0; code[len++] = OP_return;
            code[len++] = OP_push_1; code[len++] = OP_return;
        }
        CHECK(run_raw(ctx, code, len, stack, initial, NULL, NULL, NULL, &s) == JS_ASM_DONE);
        CHECK(probe.finalized == 1 && s.sp == stack + cached);
        CHECK(JS_VALUE_GET_TAG(s.result) == (logical ? JS_TAG_BOOL : JS_TAG_INT));
        CHECK(JS_VALUE_GET_INT(s.result) == !logical);
        if (cached) CHECK(JS_VALUE_GET_INT(stack[0]) == 41);
    }
}

static void frame_store_tests(JSContext *ctx)
{
#define FRAME_VARIANTS(prefix, bank, keep) \
    {OP_##prefix,bank,2,0,keep}, \
    {OP_##prefix##0,bank,0,0,keep}, {OP_##prefix##1,bank,0,1,keep}, \
    {OP_##prefix##2,bank,0,2,keep}, {OP_##prefix##3,bank,0,3,keep}
    const FrameCase cases[] = {
        FRAME_VARIANTS(put_loc,0,0), {OP_put_loc8,0,1,0,0},
        FRAME_VARIANTS(set_loc,0,1), {OP_set_loc8,0,1,0,1},
        FRAME_VARIANTS(put_arg,1,0), FRAME_VARIANTS(set_arg,1,1),
        FRAME_VARIANTS(put_var_ref,2,0), FRAME_VARIANTS(set_var_ref,2,1)
    };
#undef FRAME_VARIANTS
    JSClassDef cls = {.class_name = "FrameOverwriteProbe", .finalizer = frame_probe_finalizer};
    JS_NewClassID(&frame_probe_class);
    CHECK(JS_NewClass(JS_GetRuntime(ctx), frame_probe_class, &cls) == 0);
    for (unsigned c = 0; c < countof(cases); c++) for (int cached = 0; cached < 2; cached++) for (int alias = 0; alias < 2; alias++) {
        const FrameCase *test = &cases[c];
        JSValue slots[300], pool[1], stack[8];
        JSVarRef refs[300] = {0}, *pointers[300];
        JSAsmState state; FrameProbe probe = {0};
        uint8_t code[16]; int pc = 0;
        for (int i = 0; i < 300; i++) { slots[i] = JS_UNDEFINED; pointers[i] = &refs[i]; refs[i].pvalue = &slots[i]; }
        if (cached) { code[pc++] = OP_push_const8; code[pc++] = 0; }
        int index = frame_operand(code, &pc, test);
        JSValue old = JS_NewObjectClass(ctx, frame_probe_class);
        JS_SetOpaque(old, &probe);
        pool[0] = alias ? old : JS_NewString(ctx, "owned new frame value");
        slots[index] = alias ? JS_DupValue(ctx, old) : old;
        probe.slot = &slots[index]; probe.expected = pool[0];
        if (!cached) stack[0] = JS_DupValue(ctx, pool[0]);
        code[pc++] = test->keep ? OP_return : OP_return_undef;
        CHECK(run_raw_refs(ctx, code, pc, stack, !cached, pool, slots, slots, pointers, &state) == JS_ASM_DONE);
        CHECK(state.pc == code + pc && state.sp == stack);
        CHECK(JS_VALUE_GET_TAG(slots[index]) == JS_VALUE_GET_TAG(pool[0]) && JS_VALUE_GET_PTR(slots[index]) == JS_VALUE_GET_PTR(pool[0]));
        CHECK(probe.finalized == !alias);
        CHECK(__js_rc(JS_VALUE_GET_PTR(pool[0]))->ref_count == 2 + test->keep);
        if (test->keep) {
            CHECK(JS_VALUE_GET_TAG(state.result) == JS_VALUE_GET_TAG(pool[0]) && JS_VALUE_GET_PTR(state.result) == JS_VALUE_GET_PTR(pool[0]));
            JS_FreeValue(ctx, state.result);
        } else CHECK(JS_IsUndefined(state.result));
        probe.slot = NULL;
        JS_FreeValue(ctx, slots[index]); JS_FreeValue(ctx, pool[0]);
        CHECK(probe.finalized == 1);
    }
}

/* Checked accesses share the same retain/move protocol as unchecked frame
 * accesses; clear publishes its sentinel before destroying the previous owner. */
static void checked_frame_tests(JSContext *ctx)
{
    const struct { int op, ref, read, keep, init; } cases[] = {
        {OP_get_loc_check,0,1,1,0}, {OP_get_loc_checkthis,0,1,1,0},
        {OP_get_var_ref_check,1,1,1,0}, {OP_put_loc_check,0,0,0,0},
        {OP_set_loc_check,0,0,1,0}, {OP_put_loc_check_init,0,0,0,1},
        {OP_put_var_ref_check,1,0,0,0}, {OP_put_var_ref_check_init,1,0,0,1},
    };
    for (unsigned c = 0; c < countof(cases); c++) for (int cached = 0; cached < 2; cached++) {
        JSValue slots[258], pool[1] = {JS_NewObject(ctx)}, stack[8];
        JSVarRef ref = {0}, *refs[258] = {0};
        FrameProbe probe = {0}; JSAsmState s;
        uint8_t code[10]; int pc = 0, initial = 0;
        for (int i = 0; i < 258; i++) slots[i] = JS_UNDEFINED;
        ref.pvalue = &slots[257]; refs[257] = &ref;
        if (cases[c].init) slots[257] = JS_UNINITIALIZED;
        else if (cases[c].read) slots[257] = JS_DupValue(ctx, pool[0]);
        else {
            slots[257] = JS_NewObjectClass(ctx, frame_probe_class);
            JS_SetOpaque(slots[257], &probe); probe.slot = &slots[257]; probe.expected = pool[0];
        }
        if (cached) { code[pc++] = OP_push_const8; code[pc++] = 0; }
        else if (!cases[c].read) stack[initial++] = JS_DupValue(ctx, pool[0]);
        code[pc++] = cases[c].op; code[pc++] = 1; code[pc++] = 1;
        code[pc++] = cases[c].keep ? OP_return : OP_return_undef;
        CHECK(run_raw_refs(ctx, code, pc, stack, initial, pool, slots, NULL, refs, &s) == JS_ASM_DONE);
        CHECK(s.pc == code + pc && s.sp == stack + (cached && cases[c].read));
        CHECK(JS_VALUE_GET_PTR(slots[257]) == JS_VALUE_GET_PTR(pool[0]));
        CHECK(probe.finalized == (!cases[c].init && !cases[c].read));
        CHECK(__js_rc(JS_VALUE_GET_PTR(pool[0]))->ref_count == 2 + cases[c].keep + (cached && cases[c].read));
        if (cases[c].keep) CHECK(JS_VALUE_GET_PTR(s.result) == JS_VALUE_GET_PTR(pool[0]));
        else CHECK(JS_IsUndefined(s.result));
        JS_FreeValue(ctx, s.result);
        if (cached && cases[c].read) JS_FreeValue(ctx, stack[0]);
        JS_FreeValue(ctx, slots[257]); JS_FreeValue(ctx, pool[0]);
    }
    for (int cached = 0; cached < 2; cached++) {
        JSValue slot = JS_NewObjectClass(ctx, frame_probe_class), stack[8], arg = JS_NewObject(ctx);
        FrameProbe probe = {.slot = &slot, .expected = JS_UNINITIALIZED}; JSAsmState s;
        JS_SetOpaque(slot, &probe);
        uint8_t code[] = {OP_get_arg0, OP_set_loc_uninitialized, 0, 0, OP_return};
        stack[0] = cached ? JS_NewInt32(ctx, 0x12345678) : JS_DupValue(ctx, arg);
        CHECK(run_raw(ctx, code + !cached, sizeof(code) - !cached, stack, !cached, NULL, &slot, &arg, &s) == JS_ASM_DONE);
        CHECK(probe.finalized == 1 && JS_VALUE_GET_TAG(slot) == JS_TAG_UNINITIALIZED);
        CHECK(s.sp == stack && JS_VALUE_GET_PTR(s.result) == JS_VALUE_GET_PTR(arg));
        CHECK(__js_rc(JS_VALUE_GET_PTR(arg))->ref_count == 2);
        JS_FreeValue(ctx, s.result); JS_FreeValue(ctx, arg);
    }
}

static void private_completion_tests(JSContext *ctx)
{
    for (int missing = 0; missing < 2; missing++) for (int cached = 0; cached < 2; cached++) {
        JSAtom atom = JS_NewAtom(ctx, "completion-private");
        JSValue key = JS_NewSymbolFromAtom(ctx, atom, JS_ATOM_TYPE_PRIVATE);
        JS_FreeAtom(ctx, atom);
        JSValue object = JS_NewObjectClass(ctx, frame_probe_class), value = JS_NewObject(ctx);
        FrameProbe probe = {0}; JS_SetOpaque(object, &probe);
        CHECK(JS_DefinePrivateField(ctx, object, key, JS_DupValue(ctx, value)) == 0);
        JSValue query = missing ? JS_NewSymbolFromAtom(ctx, JS_ATOM_empty_string, JS_ATOM_TYPE_PRIVATE) : JS_DupValue(ctx, key);
        JSValue stack[8] = {object, JS_NewInt32(ctx, 0x12345678)};
        JSAsmState state; uint8_t code[5]; int pc = 0;
        probe.slot = &stack[0]; probe.expected = object;
        if (cached) { code[pc++] = OP_push_const8; code[pc++] = 0; }
        else stack[1] = JS_DupValue(ctx, query);
        code[pc++] = OP_get_private_field; code[pc++] = OP_return;
        CHECK(run_raw(ctx, code, pc, stack, cached ? 1 : 2, &query, NULL, NULL, &state) == JS_ASM_DONE);
        CHECK(probe.finalized == 1 && state.sp == stack);
        CHECK(JS_IsException(state.result) == missing);
        if (missing) JS_FreeValue(ctx, JS_GetException(ctx));
        else CHECK(JS_VALUE_GET_PTR(state.result) == JS_VALUE_GET_PTR(value));
        CHECK(__js_rc(JS_VALUE_GET_PTR(value))->ref_count == 2 - missing);
        CHECK(__js_rc(JS_VALUE_GET_PTR(query))->ref_count == (missing ? 1 : 2));
        JS_FreeValue(ctx, state.result); JS_FreeValue(ctx, value);
        JS_FreeValue(ctx, query); JS_FreeValue(ctx, key);
    }
}

typedef struct IndexedLifetimeProbe {
    void *array, *element;
    JSValue *key_cell;
    int during_call, arrays_freed;
} IndexedLifetimeProbe;
static IndexedLifetimeProbe *indexed_lifetime_probe;
static JSClassFinalizer *indexed_original_array_finalizer;

static void indexed_array_finalizer(JSRuntime *rt, JSValue value)
{
    IndexedLifetimeProbe *probe = indexed_lifetime_probe;
    if (probe && JS_VALUE_GET_PTR(value) == probe->array) {
        probe->arrays_freed++;
        if (probe->during_call) {
            /* The result owns a reference before the receiver is destroyed;
             * C must also see the materialized cached integer key. */
            CHECK(__js_rc(probe->element)->ref_count == 2);
            CHECK(JS_VALUE_GET_TAG(*probe->key_cell) == JS_TAG_INT &&
                  JS_VALUE_GET_INT(*probe->key_cell) == 0);
        }
    }
    indexed_original_array_finalizer(rt, value);
}

static void indexed_lifetime_tests(JSContext *ctx)
{
    JSRuntime *rt = JS_GetRuntime(ctx);
    indexed_original_array_finalizer = rt->class_array[JS_CLASS_ARRAY].finalizer;
    rt->class_array[JS_CLASS_ARRAY].finalizer = indexed_array_finalizer;
    for (int keep = 0; keep < 2; keep++) for (int cached = 0; cached < 2; cached++) {
        JSValue stack[8], array = JS_NewArray(ctx);
        FrameProbe element = {0};
        JSValue value = JS_NewObjectClass(ctx, frame_probe_class);
        JS_SetOpaque(value, &element);
        IndexedLifetimeProbe probe = {JS_VALUE_GET_PTR(array), JS_VALUE_GET_PTR(value), &stack[1], 1, 0};
        CHECK(JS_SetPropertyUint32(ctx, array, 0, value) >= 0);
        stack[0] = array; /* Transfer the last receiver owner into the VM. */
        stack[1] = cached ? JS_UNINITIALIZED : JS_NewInt32(ctx, 0);
        uint8_t code[8]; int pc = 0;
        if (cached) code[pc++] = OP_push_0;
        code[pc++] = keep ? OP_get_array_el2 : OP_get_array_el;
        put_u32(code + pc, 0); pc += 4;
        code[pc++] = OP_return;
        JSAsmState state;
        indexed_lifetime_probe = &probe;
        CHECK(run_raw(ctx, code, pc, stack, cached ? 1 : 2, NULL, NULL, NULL, &state) == JS_ASM_DONE);
        probe.during_call = 0;
        CHECK(state.pc == code + pc && state.sp == stack + keep);
        CHECK(JS_IsObject(state.result) && JS_VALUE_GET_PTR(state.result) == probe.element);
        CHECK(probe.arrays_freed == !keep && element.finalized == 0);
        CHECK(__js_rc(probe.element)->ref_count == 1 + keep);
        JS_FreeValue(ctx, state.result);
        if (keep) {
            CHECK(element.finalized == 0);
            JS_FreeValue(ctx, stack[0]);
        }
        CHECK(probe.arrays_freed == 1 && element.finalized == 1);
        indexed_lifetime_probe = NULL;
    }
    rt->class_array[JS_CLASS_ARRAY].finalizer = indexed_original_array_finalizer;
}

static void indexed_generic_tests(JSContext *ctx)
{
    const char *sources[] = {
        "[[{},'value',Symbol('element'),1n << 100n],0]",
        "[[{},'value',Symbol('element'),1n << 100n],1]",
        "[[{},'value',Symbol('element'),1n << 100n],2]",
        "[[{},'value',Symbol('element'),1n << 100n],3]",
        "[Object.defineProperty([0],'0',{get(){return 17}}),0]",
        "[Object.create({0:19}),0]", "[({0:23}),0]",
        "[new Proxy([29],{get(target,key){return target[key]}}),0]",
        "['abc',1]", "[['key'],{toString(){return '0'}}]",
        "[{}, {toString(){throw 47}}]", "[null,0]", "[undefined,0]",
        "[null,{toString(){throw 53}}]"
    };
    for (unsigned i = 0; i < countof(sources); i++) {
        JSValue pair = JS_Eval(ctx, sources[i], strlen(sources[i]), "<indexed-generic>", JS_EVAL_TYPE_GLOBAL);
        CHECK(!JS_IsException(pair));
        JSValue receiver = JS_GetPropertyUint32(ctx, pair, 0), key = JS_GetPropertyUint32(ctx, pair, 1);
        JS_FreeValue(ctx, pair);
        JSValue expected = JS_GetPropertyValue(ctx, receiver, JS_DupValue(ctx, key));
        int throwing = JS_IsException(expected);
        if (throwing) expected = JS_GetException(ctx);
        for (int keep = 0; keep < 2; keep++) for (int cached = 0; cached < 2; cached++) {
            int key_refs = JS_VALUE_HAS_REF_COUNT(key) ? __js_rc(JS_VALUE_GET_PTR(key))->ref_count : 0;
            JSValue stack[8] = {JS_DupValue(ctx, receiver), JS_UNINITIALIZED};
            uint8_t code[9]; int pc = 0;
            if (cached) { code[pc++] = OP_push_const8; code[pc++] = 0; }
            else stack[1] = JS_DupValue(ctx, key);
            code[pc++] = keep ? OP_get_array_el2 : OP_get_array_el;
            put_u32(code + pc, 0); pc += 4;
            code[pc++] = OP_return;
            JSAsmState state;
            CHECK(run_raw(ctx, code, pc, stack, cached ? 1 : 2, &key, NULL, NULL, &state) == JS_ASM_DONE);
            if (throwing) {
                CHECK(JS_IsException(state.result) && state.sp == stack);
                JSValue actual = JS_GetException(ctx);
                if (JS_IsError(ctx, expected)) {
                    const char *a = JS_ToCString(ctx, actual), *b = JS_ToCString(ctx, expected);
                    CHECK(a && b && !strcmp(a, b));
                    JS_FreeCString(ctx, a); JS_FreeCString(ctx, b);
                } else CHECK(js_same_value(ctx, actual, expected));
                JS_FreeValue(ctx, actual);
            } else {
                CHECK(js_same_value(ctx, state.result, expected));
                CHECK(state.pc == code + pc && state.sp == stack + keep);
                JS_FreeValue(ctx, state.result);
                if (keep) { CHECK(js_same_value(ctx, stack[0], receiver)); JS_FreeValue(ctx, stack[0]); }
            }
            if (JS_VALUE_HAS_REF_COUNT(key)) CHECK(__js_rc(JS_VALUE_GET_PTR(key))->ref_count == key_refs);
        }
        JS_FreeValue(ctx, expected); JS_FreeValue(ctx, key); JS_FreeValue(ctx, receiver);
    }
}

static JSValue atom_owner_throw(JSContext *ctx, JSValueConst this_val,
                                int argc, JSValueConst *argv)
{
    (void)this_val; (void)argc; (void)argv;
    return JS_Throw(ctx, JS_NewInt32(ctx, 47));
}

static void atom_resource_tests(JSContext *ctx)
{
    const int opcodes[] = {OP_delete, OP_in, OP_get_super_value, OP_put_super_value};
    JSRuntime *rt = JS_GetRuntime(ctx);
    for (int kind = 0; kind < 4; kind++) for (int failure = 0; failure < 3; failure++) {
        if (failure == 1 && kind < 2) continue; /* Throw after successful atom conversion. */
        for (int cached = 0; cached < 2; cached++) {
            JSAtom atom = JS_NewAtom(ctx, "raw-owned-atom-resource");
            CHECK(atom && !__JS_AtomIsTaggedInt(atom));
            JSValue object = JS_NewObject(ctx), prototype = JS_NewObject(ctx);
            JSValue value = JS_NewObject(ctx), key;
            if (kind >= 2) CHECK(JS_SetPrototype(ctx, object, prototype) == 1);
            if (failure == 2) {
                key = JS_NewObject(ctx);
                CHECK(JS_SetPropertyStr(ctx, key, "toString",
                      JS_NewCFunction(ctx, atom_owner_throw, "toString", 0)) >= 0);
            } else key = JS_AtomToString(ctx, atom);
            JSValue target = kind >= 2 ? prototype : object;
            if (failure == 1) {
                JSValue callback = JS_NewCFunction(ctx, atom_owner_throw, "atom_throw", kind == 3);
                CHECK(JS_DefinePropertyGetSet(ctx, target, atom,
                      kind == 2 ? callback : JS_UNDEFINED,
                      kind == 3 ? callback : JS_UNDEFINED, JS_PROP_CONFIGURABLE) >= 0);
            } else {
                CHECK(JS_DefinePropertyValue(ctx, target, atom,
                      kind == 2 ? JS_DupValue(ctx, value) : JS_NewInt32(ctx, 17), JS_PROP_C_W_E) >= 0);
            }
            int atom_refs = __js_rc(rt->atom_array[atom])->ref_count;
            int object_refs = __js_rc(JS_VALUE_GET_PTR(object))->ref_count;
            int prototype_refs = __js_rc(JS_VALUE_GET_PTR(prototype))->ref_count;
            int value_refs = __js_rc(JS_VALUE_GET_PTR(value))->ref_count;
            JSValue operands[4], stack[8]; int count;
            if (kind == 0) { operands[0] = object; operands[1] = key; count = 2; }
            else if (kind == 1) { operands[0] = key; operands[1] = object; count = 2; }
            else {
                operands[0] = object; operands[1] = prototype; operands[2] = key;
                operands[3] = value; count = kind == 2 ? 3 : 4;
            }
            for (int i = 0; i < count - cached; i++) stack[i] = JS_DupValue(ctx, operands[i]);
            stack[count - cached] = JS_UNINITIALIZED; /* Reserved cached cell stays poisoned. */
            uint8_t code[5]; int pc = 0;
            JSValue top = operands[count - 1];
            if (cached) { code[pc++] = OP_push_const8; code[pc++] = 0; }
            code[pc++] = opcodes[kind];
            code[pc++] = kind == 3 ? OP_return_undef : OP_return;
            JSAsmState state;
            CHECK(run_raw(ctx, code, pc, stack, count - cached, &top, NULL, NULL, &state) == JS_ASM_DONE);
            CHECK(state.sp == stack);
            CHECK(JS_IsException(state.result) == (failure != 0));
            if (failure) {
                JSValue error = JS_GetException(ctx);
                CHECK(JS_VALUE_GET_TAG(error) == JS_TAG_INT && JS_VALUE_GET_INT(error) == 47);
                JS_FreeValue(ctx, error);
            } else if (kind < 2) CHECK(JS_IsBool(state.result) && JS_VALUE_GET_BOOL(state.result));
            else if (kind == 2) CHECK(js_same_value(ctx, state.result, value));
            else CHECK(JS_IsUndefined(state.result));
            int atom_delta = failure ? 0 : kind == 0 ? -1 : kind == 3 ? 1 : 0;
            CHECK(__js_rc(rt->atom_array[atom])->ref_count == atom_refs + atom_delta);
            CHECK(__js_rc(JS_VALUE_GET_PTR(object))->ref_count == object_refs);
            CHECK(__js_rc(JS_VALUE_GET_PTR(prototype))->ref_count == prototype_refs);
            CHECK(__js_rc(JS_VALUE_GET_PTR(value))->ref_count == value_refs + (!failure && kind >= 2));
            JS_FreeValue(ctx, state.result);
            JS_FreeValue(ctx, key); JS_FreeValue(ctx, object);
            JS_FreeValue(ctx, prototype); JS_FreeValue(ctx, value); JS_FreeAtom(ctx, atom);
        }
    }
}

static void heap_store_lifetime_tests(JSContext *ctx)
{
    for (int array = 0; array < 2; array++) for (int cached = 0; cached < 2; cached++) for (int alias = 0; alias < 2; alias++) {
        FrameProbe probe = {0};
        JSValue object = array ? JS_NewArray(ctx) : JS_NewObject(ctx);
        JSValue value = alias ? JS_NewObjectClass(ctx, frame_probe_class) : JS_NewObject(ctx);
        JSValue previous = alias ? JS_DupValue(ctx, value) : JS_NewObjectClass(ctx, frame_probe_class);
        JS_SetOpaque(previous, &probe);
        JSAtom atom = array ? JS_ATOM_NULL : JS_NewAtom(ctx, "heap-replaced-owner");
        if (array) CHECK(JS_SetPropertyUint32(ctx, object, 0, previous) >= 0);
        else CHECK(JS_DefinePropertyValue(ctx, object, atom, previous, JS_PROP_C_W_E) >= 0);
        JSObject *receiver = JS_VALUE_GET_OBJ(object);
        JSValue *slot;
        if (array) slot = &receiver->u.array.u.values[0];
        else {
            JSProperty *property;
            JSShapeProperty *shape_property = find_own_property(&property, receiver, atom);
            CHECK(shape_property != NULL); slot = &property->u.value;
        }
        JSValue stack[8] = {JS_DupValue(ctx, object)};
        int count = array ? 3 : 2;
        if (array) stack[1] = JS_NewInt32(ctx, 0);
        stack[count - 1] = cached ? JS_NewInt32(ctx, 0x12345678) : JS_DupValue(ctx, value);
        probe.slot = slot; probe.expected = value;
        probe.vm_top = &stack[count - 1]; probe.expected_top = value; probe.expected_refs = 2;
        uint8_t code[13]; int pc = 0;
        if (cached) { code[pc++] = OP_push_const8; code[pc++] = 0; }
        code[pc++] = array ? OP_put_array_el : OP_put_field;
        if (!array) for (int byte = 0; byte < 4; byte++) code[pc++] = atom >> (byte * 8);
        put_u32(code + pc, 0); pc += 4;
        code[pc++] = OP_return_undef;
        JSAsmState state;
        CHECK(run_raw(ctx, code, pc, stack, count - cached, &value, NULL, NULL, &state) == JS_ASM_DONE);
        CHECK(state.pc == code + pc && state.sp == stack && JS_IsUndefined(state.result));
        CHECK(probe.finalized == !alias);
        CHECK(__js_rc(JS_VALUE_GET_PTR(value))->ref_count == 2);
        CHECK(__js_rc(JS_VALUE_GET_PTR(object))->ref_count == 1);
        JSValue actual = array ? JS_GetPropertyUint32(ctx, object, 0) : JS_GetProperty(ctx, object, atom);
        CHECK(js_same_value(ctx, actual, value)); JS_FreeValue(ctx, actual);
        probe.slot = NULL; probe.vm_top = NULL; probe.expected_refs = 0;
        JS_FreeValue(ctx, object); JS_FreeValue(ctx, value); JS_FreeAtom(ctx, atom);
        CHECK(probe.finalized == 1);
    }
}

int main(void)
{
    JSRuntime *rt = JS_NewRuntime();
    JSContext *ctx = JS_NewContext(rt);
    CHECK(rt && ctx);
    branch_tests(ctx);
    native_value_tests(ctx);
    frame_load_tests(ctx);
    captured_branch_tests(ctx);
    frame_store_tests(ctx);
    checked_frame_tests(ctx);
    private_completion_tests(ctx);
    atom_resource_tests(ctx);
    heap_store_lifetime_tests(ctx);
    stack_transform_tests(ctx);
    control_boundary_tests(ctx);
    post_update_storage_tests(ctx);
    numeric_path_tests(ctx);
    indexed_path_tests(ctx);
    indexed_lifetime_tests(ctx);
    indexed_generic_tests(ctx);
    truthy_path_tests(ctx);
    cached_store_tests(ctx);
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
