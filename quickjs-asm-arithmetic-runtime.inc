/* Fixed-operation semantic slow paths for native arithmetic handlers.
 * Include after js_asm_exception in quickjs-asm-bridge.inc. MIT license.
 * These functions neither decode bytecode nor commit the live PC.
 * The 25 fixed arithmetic/coercion calls below retain the engine's value
 * conversion, BigInt, string and comparison algorithms. They consume/write
 * their JSValue operand cells; assembly owns successful VM-SP adjustment.
 * Error unwinding is shared with the interpreter exception machinery.
 */
_Static_assert(JS_TAG_FLOAT64 == 8, "native arithmetic float tag");
#define ARITH_HELPER(name, expression) \
int js_asm_arith_ ## name(JSAsmState *s) \
{ \
    s->sf->cur_pc = s->pc; \
    if ((expression)) \
        return js_asm_exception(s, s->pc); \
    return JS_ASM_NEXT; \
}
ARITH_HELPER(add, js_add_slow(s->b->realm, s->sp))
ARITH_HELPER(sub, js_binary_arith_slow(s->b->realm, s->sp, OP_sub))
ARITH_HELPER(mul, js_binary_arith_slow(s->b->realm, s->sp, OP_mul))
ARITH_HELPER(div, js_binary_arith_slow(s->b->realm, s->sp, OP_div))
ARITH_HELPER(mod, js_binary_arith_slow(s->b->realm, s->sp, OP_mod))
ARITH_HELPER(pow, js_binary_arith_slow(s->b->realm, s->sp, OP_pow))
ARITH_HELPER(shl, js_binary_logic_slow(s->b->realm, s->sp, OP_shl))
ARITH_HELPER(sar, js_binary_logic_slow(s->b->realm, s->sp, OP_sar))
ARITH_HELPER(shr, js_shr_slow(s->b->realm, s->sp))
ARITH_HELPER(and, js_binary_logic_slow(s->b->realm, s->sp, OP_and))
ARITH_HELPER(or, js_binary_logic_slow(s->b->realm, s->sp, OP_or))
ARITH_HELPER(xor, js_binary_logic_slow(s->b->realm, s->sp, OP_xor))
ARITH_HELPER(neg, js_unary_arith_slow(s->b->realm, s->sp, OP_neg))
ARITH_HELPER(not, js_not_slow(s->b->realm, s->sp))
ARITH_HELPER(inc, js_unary_arith_slow(s->b->realm, s->sp, OP_inc))
ARITH_HELPER(dec, js_unary_arith_slow(s->b->realm, s->sp, OP_dec))
ARITH_HELPER(plus, js_unary_arith_slow(s->b->realm, s->sp, OP_plus))
ARITH_HELPER(post_inc, js_post_inc_slow(s->b->realm, s->sp, OP_post_inc))
ARITH_HELPER(post_dec, js_post_inc_slow(s->b->realm, s->sp, OP_post_dec))
ARITH_HELPER(lt, js_relational_slow(s->b->realm, s->sp, OP_lt))
ARITH_HELPER(lte, js_relational_slow(s->b->realm, s->sp, OP_lte))
ARITH_HELPER(gt, js_relational_slow(s->b->realm, s->sp, OP_gt))
ARITH_HELPER(gte, js_relational_slow(s->b->realm, s->sp, OP_gte))
ARITH_HELPER(eq, js_eq_slow(s->b->realm, s->sp, 0))
ARITH_HELPER(neq, js_eq_slow(s->b->realm, s->sp, 1))
/* Only object-layout-dependent classification crosses the C boundary.
 * No operand-stack mutation or opcode dispatch is hidden in these helpers. */
JSAtom js_asm_typeof_object(JSContext *ctx, JSValueConst value)
{
    JSObject *p = JS_VALUE_GET_OBJ(value);
    if (p->is_HTMLDDA)
        return JS_ATOM_undefined;
    return JS_IsFunction(ctx, value) ? JS_ATOM_function : JS_ATOM_object;
}
JSValue js_asm_typeof_string(JSContext *ctx, JSAtom atom)
{
    return JS_AtomToString(ctx, atom);
}
#undef ARITH_HELPER

/* Temporary-cell coercion helpers. Assembly owns local-slot lookup,
 * operand duplication/release, string dispatch, replacement and VM stack.
 * The existing coercion algorithms consume their temporary operand cells,
 * write the result there, and return an error without unwinding here. */
int js_asm_local_add_cells(JSAsmState *s, JSValue *end)
{
    s->sf->cur_pc = s->pc;
    return js_add_slow(s->b->realm, end);
}
int js_asm_local_cells_inc_loc(JSAsmState *s, JSValue *end)
{
    s->sf->cur_pc = s->pc;
    return js_unary_arith_slow(s->b->realm, end, OP_inc);
}
int js_asm_local_cells_dec_loc(JSAsmState *s, JSValue *end)
{
    s->sf->cur_pc = s->pc;
    return js_unary_arith_slow(s->b->realm, end, OP_dec);
}
int js_asm_local_concat_in_place(JSAsmState *s, JSString *str, JSValueConst rhs)
{
    s->sf->cur_pc = s->pc;
    return JS_ConcatStringInPlace(s->b->realm, str, rhs);
}
JSValue js_asm_local_concat(JSAsmState *s, JSValue lhs, JSValue rhs)
{
    s->sf->cur_pc = s->pc;
    return JS_ConcatString(s->b->realm, lhs, rhs);
}

_Static_assert(JS_TAG_OBJECT == -1 && JS_TAG_BIG_INT == JS_ASM_TAG_BIG_INT &&
               JS_TAG_SYMBOL == JS_ASM_TAG_SYMBOL && JS_TAG_STRING == JS_ASM_TAG_STRING &&
               JS_TAG_STRING_ROPE == JS_ASM_TAG_STRING_ROPE, "native typeof tags");

/* Borrowed operands: assembly owns releases, boolean construction and SP. */
int js_asm_strict_compare(JSContext *ctx, JSValueConst a, JSValueConst b)
{
    return js_strict_eq2(ctx, a, b, JS_EQ_STRICT);
}
int js_asm_truthy(JSContext *ctx, JSValueConst value)
{
    return JS_ToBool(ctx, value);
}
