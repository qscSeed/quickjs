/* Function invocation, environment construction and resource-management services.
 * Operands arrive already decoded. These are not opcode executors/dispatchers. */
void js_asm_control_invalid(JSAsmState *s, unsigned opcode)
{
    JS_ThrowInternalError(s->b->realm, "invalid opcode: pc=%u opcode=0x%02x",
                         (unsigned)(s->pc - s->b->byte_code_buf - 1), opcode);
}
JSValue js_asm_control_closure(JSAsmState *s, JSValue bfunc)
{
    return js_closure(s->b->realm, bfunc, s->var_refs, s->sf, FALSE);
}
int js_asm_control_strict_this(JSAsmState *s)
{
    return !!(s->b->js_mode & JS_MODE_STRICT);
}
JSValue js_asm_control_global_object(JSAsmState *s) { return s->b->realm->global_obj; }
JSValue js_asm_control_to_object(JSAsmState *s, JSValue value)
{
    return JS_ToObject(s->b->realm, value);
}
JSValue js_asm_control_arguments(JSAsmState *s)
{
    return js_build_arguments(s->b->realm, s->argc, (JSValueConst *)s->argv);
}
JSValue js_asm_control_mapped_arguments(JSAsmState *s)
{
    return js_build_mapped_arguments(s->b->realm, s->argc, (JSValueConst *)s->argv,
                                     s->sf, min_int(s->argc, s->b->arg_count));
}
JSValue *js_asm_control_current_function(JSAsmState *s) { return &s->sf->cur_func; }
JSValue js_asm_control_home_object(JSAsmState *s)
{
    JSObject *home = JS_VALUE_GET_OBJ(s->sf->cur_func)->u.func.home_object;
    return home ? JS_MKPTR(JS_TAG_OBJECT, home) : JS_UNDEFINED;
}
JSValue js_asm_control_null_proto(JSAsmState *s) { return JS_NewObjectProto(s->b->realm, JS_NULL); }
JSValue js_asm_control_import_meta(JSAsmState *s) { return js_import_meta(s->b->realm); }
void js_asm_control_bad_special(void) { abort(); }
JSValue js_asm_control_rest(JSAsmState *s, unsigned count, JSValue *values)
{
    return js_create_array(s->b->realm, count, (JSValueConst *)values);
}
#ifdef CONFIG_ASM_CALL_TEST
static unsigned js_asm_test_c_bytecode_calls;
static unsigned js_asm_test_base_constructor_entries;
static unsigned js_asm_test_c_base_constructors;
static unsigned js_asm_test_small_apply_calls;
#ifdef CONFIG_ASM_AARCH64
static unsigned js_asm_test_builtin_misses[JS_ASM_BUILTIN_PUSH + 1];
static unsigned js_asm_test_builtin_grows;
#endif
static void js_asm_test_call(JSValue func)
{
    if (JS_IsObject(func)) {
        JSObject *p = JS_VALUE_GET_OBJ(func);
#ifdef CONFIG_ASM_AARCH64
        if (p->class_id == JS_CLASS_IR_BUILTIN)
            js_asm_test_builtin_misses[p->u.cfunc.ir_entry]++;
#endif
        if (p->class_id == JS_CLASS_BYTECODE_FUNCTION &&
            p->u.func.function_bytecode->func_kind == JS_FUNC_NORMAL)
            js_asm_test_c_bytecode_calls++;
    }
}
#endif
/* Keep the native apply frame and public call's COPY_ARGV behavior. A short
 * immutable argument list needs no heap allocation; duplicates and releases
 * occur in the same order as build_arg_list/free_arg_list. Guards perform no
 * observable property access, so an ineligible list can use the original path.
 * Caller checks object/fast_array/count <= 4. Kept out of line so small-list
 * eligibility does not enlarge all call sites. */
static __attribute__((noinline)) BOOL js_asm_try_small_apply(JSContext *ctx,
    JSValueConst func, JSValueConst *argv, int magic, JSValue *result)
{
    JSObject *p = JS_VALUE_GET_OBJ(argv[1]);
    JSProperty *pr;
    JSShapeProperty *prs;
    JSValue values[4];
    uint32_t len = p->u.array.count;
    if (p->class_id != JS_CLASS_ARRAY && p->class_id != JS_CLASS_ARGUMENTS &&
        p->class_id != JS_CLASS_MAPPED_ARGUMENTS)
        return FALSE;
    prs = find_own_property(&pr, p, JS_ATOM_length);
    if (!prs || (prs->flags & JS_PROP_TMASK) ||
        JS_VALUE_GET_TAG(pr->u.value) != JS_TAG_INT ||
        (uint32_t)JS_VALUE_GET_INT(pr->u.value) != len)
        return FALSE;
#ifdef CONFIG_ASM_CALL_TEST
    js_asm_test_small_apply_calls++;
#endif
    for (uint32_t i = 0; i < len; i++) {
        JSValueConst value = p->class_id == JS_CLASS_MAPPED_ARGUMENTS
            ? *p->u.array.u.var_refs[i]->pvalue : p->u.array.u.values[i];
        values[i] = JS_DupValue(ctx, value);
    }
    if (magic & 1)
        *result = JS_CallConstructor2(ctx, func, argv[0], len, values);
    else
        *result = JS_Call(ctx, func, argv[0], len, values);
    for (uint32_t i = 0; i < len; i++) JS_FreeValue(ctx, values[i]);
    return TRUE;
}
JSValue js_asm_control_call(JSAsmState *s, JSValue func, unsigned argc, JSValue *argv)
{
#ifdef CONFIG_ASM_CALL_TEST
    js_asm_test_call(func);
#endif
    s->sf->cur_pc = s->pc;
    return JS_CallInternal(s->b->realm, func, JS_UNDEFINED, JS_UNDEFINED, argc, argv, 0);
}
JSValue js_asm_control_call_method(JSAsmState *s, JSValue func, JSValue receiver,
                                   unsigned argc, JSValue *argv)
{
#ifdef CONFIG_ASM_CALL_TEST
    js_asm_test_call(func);
#endif
    s->sf->cur_pc = s->pc;
    return JS_CallInternal(s->b->realm, func, receiver, JS_UNDEFINED, argc, argv, 0);
}
/* Preparation performs exactly the first constructor poll and the existing
 * allocation/prototype algorithm. UNINITIALIZED means use the generic entry,
 * with no poll or other observable operation performed by this service. */
JSValue js_asm_prepare_base_constructor(JSAsmState *s, JSValue func, JSValue target)
{
    JSObject *p;
    JSFunctionBytecode *b;
    JSContext *ctx = s->b->realm;
    if (!JS_IsObject(func) || !JS_IsObject(target)) return JS_UNINITIALIZED;
    p = JS_VALUE_GET_OBJ(func);
    if (p->class_id != JS_CLASS_BYTECODE_FUNCTION || !p->is_constructor)
        return JS_UNINITIALIZED;
    b = p->u.func.function_bytecode;
    if (b->func_kind != JS_FUNC_NORMAL || b->is_derived_class_constructor)
        return JS_UNINITIALIZED;
#ifdef CONFIG_ASM_CALL_TEST
    js_asm_test_base_constructor_entries++;
#endif
    s->sf->cur_pc = s->pc;
    if (js_poll_interrupts(ctx)) return JS_EXCEPTION;
    // An interrupt callback may change the public constructor bit.
    if (!p->is_constructor) return JS_ThrowTypeErrorNotAConstructor(ctx, func);
    return JS_CreateFromConstructor(ctx, target, JS_CLASS_OBJECT);
}
int js_asm_constructor_poll(JSAsmState *s)
{
    // The receiver must be released before the caller unwinds its operands.
    return __js_poll_interrupts(s->b->realm);
}
JSValue js_asm_constructor_overflow(JSAsmState *s)
{
    return JS_ThrowStackOverflow(s->b->realm);
}
JSValue js_asm_control_call_constructor(JSAsmState *s, JSValue func, JSValue new_target,
                                        unsigned argc, JSValue *argv)
{
#ifdef CONFIG_ASM_CALL_TEST
    if (JS_IsObject(func)) {
        JSObject *p = JS_VALUE_GET_OBJ(func);
        if (p->class_id == JS_CLASS_BYTECODE_FUNCTION && p->is_constructor &&
            p->u.func.function_bytecode->func_kind == JS_FUNC_NORMAL &&
            !p->u.func.function_bytecode->is_derived_class_constructor)
            js_asm_test_c_base_constructors++;
    }
#endif
    s->sf->cur_pc = s->pc;
    return JS_CallConstructorInternal(s->b->realm, func, new_target, argc, argv, 0);
}
int js_asm_control_is_eval(JSAsmState *s, JSValue func)
{
    return js_same_value(s->b->realm, func, s->b->realm->eval_obj);
}
JSValue js_asm_control_eval_value(JSAsmState *s, JSValue source, int scope)
{
    s->sf->cur_pc = s->pc;
    return JS_EvalObject(s->b->realm, JS_UNDEFINED, source,
                         JS_EVAL_TYPE_DIRECT, scope + ARG_SCOPE_END);
}
JSValue js_asm_control_apply(JSAsmState *s, unsigned magic, JSValue func, JSValue *args)
{
    s->sf->cur_pc = s->pc;
    return js_function_apply(s->b->realm, func, 2, (JSValueConst *)args, magic);
}
JSValue *js_asm_control_build_args(JSAsmState *s, JSValue array, uint32_t *count)
{
    s->sf->cur_pc = s->pc;
    return build_arg_list(s->b->realm, count, array);
}
void js_asm_control_free_args(JSAsmState *s, JSValue *args, unsigned count)
{
    free_arg_list(s->b->realm, args, count);
}
JSValue js_asm_control_array(JSAsmState *s, unsigned count, JSValue *values)
{
    return js_create_array_free(s->b->realm, count, values);
}
void js_asm_control_ctor_return_error(JSAsmState *s)
{
    JS_ThrowTypeError(s->caller_ctx, "derived class constructor must return an object or undefined");
}
void js_asm_control_not_ctor(JSAsmState *s)
{
    JS_ThrowTypeError(s->b->realm, "class constructors must be invoked with 'new'");
}
JSValue js_asm_control_constructor_copy(JSAsmState *s, JSValue func, JSValue target,
                                         unsigned count, JSValue *argv)
{
    s->sf->cur_pc = s->pc;
    return JS_CallConstructor2(s->b->realm, func, target, count, (JSValueConst *)argv);
}
int js_asm_control_check_brand(JSAsmState *s, JSValue object, JSValue brand)
{
    return JS_CheckBrand(s->b->realm, object, brand);
}
void js_asm_control_brand_error(JSAsmState *s)
{
    JS_ThrowTypeError(s->b->realm, "invalid brand on object");
}
int js_asm_control_add_brand(JSAsmState *s, JSValue object, JSValue brand)
{
    return JS_AddBrand(s->b->realm, object, brand);
}
void js_asm_control_throw(JSAsmState *s, JSValue value)
{
    JS_Throw(s->b->realm, value);
}
void js_asm_control_error_readonly(JSAsmState *s, JSAtom atom)
{ JS_ThrowTypeErrorReadOnly(s->b->realm, JS_PROP_THROW, atom); }
void js_asm_control_error_redeclare(JSAsmState *s, JSAtom atom)
{ JS_ThrowSyntaxErrorVarRedeclaration(s->b->realm, atom); }
void js_asm_control_error_uninitialized(JSAsmState *s, JSAtom atom)
{ JS_ThrowReferenceErrorUninitialized(s->b->realm, atom); }
void js_asm_control_error_super(JSAsmState *s)
{ JS_ThrowReferenceError(s->b->realm, "unsupported reference to 'super'"); }
void js_asm_control_error_iterator(JSAsmState *s)
{ JS_ThrowTypeError(s->b->realm, "iterator does not have a throw method"); }
void js_asm_control_error_assignment(JSAsmState *s)
{ JS_ThrowReferenceError(s->b->realm, "invalid assignment left-hand side"); }
void js_asm_control_error_kind(JSAsmState *s, unsigned kind)
{ JS_ThrowInternalError(s->b->realm, "invalid throw var type %d", kind); }
JSValue js_asm_control_regexp(JSAsmState *s, JSValue pattern, JSValue compiled)
{
    return JS_NewRegexp(s->b->realm, pattern, compiled);
}
JSValue js_asm_control_super(JSAsmState *s, JSValue object)
{
    s->sf->cur_pc = s->pc;
    return JS_GetPrototype(s->b->realm, object);
}
JSValue js_asm_control_import(JSAsmState *s, JSValue name, JSValue options)
{
    s->sf->cur_pc = s->pc;
    return js_dynamic_import(s->b->realm, name, options);
}
JSValue js_asm_control_suppressed(JSAsmState *s, JSValue previous, JSValue next)
{
    return js_new_suppressed_error(s->b->realm, next, previous);
}
JSValue js_asm_control_get_exception(JSAsmState *s)
{
    return JS_GetException(s->b->realm);
}
JSValue js_asm_control_dispose_call(JSAsmState *s, JSValue value, JSValue method)
{
    s->sf->cur_pc = s->pc;
    return JS_Call(s->b->realm, method, value, 0, NULL);
}
JSValue js_asm_control_using_method(JSAsmState *s, unsigned hint, JSValue value)
{
    JSValue method;
    s->sf->cur_pc = s->pc;
    if (js_op_using_check(s->b->realm, value, hint, &method)) return JS_EXCEPTION;
    return method;
}

/* Closing captured slots may detach references and invoke destruction. Ordinary
 * uncaptured JS frames never enter this cold semantic helper. */
void js_asm_call_close_refs(JSAsmState *s)
{
    close_var_refs(s->b->realm->rt, s->b, s->sf);
}

int js_asm_call_stack_overflow(JSAsmState *s)
{
    JS_ThrowStackOverflow(s->b->realm);
    return js_asm_exception(s, s->pc);
}
