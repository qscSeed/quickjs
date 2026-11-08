/* Function invocation, environment construction and resource-management services.
 * Operands arrive already decoded. These are not opcode executors/dispatchers. */
void js_asm_control_invalid(JSAsmState *s, unsigned opcode)
{
    JS_ThrowInternalError(s->ctx, "invalid opcode: pc=%u opcode=0x%02x",
                         (unsigned)(s->pc - s->byte_code - 1), opcode);
}
JSValue js_asm_control_closure(JSAsmState *s, JSValue bfunc)
{
    return js_closure(s->ctx, bfunc, s->var_refs, s->sf, FALSE);
}
int js_asm_control_strict_this(JSAsmState *s)
{
    return !!(s->b->js_mode & JS_MODE_STRICT);
}
JSValue js_asm_control_global_object(JSAsmState *s) { return s->ctx->global_obj; }
JSValue js_asm_control_to_object(JSAsmState *s, JSValue value)
{
    return JS_ToObject(s->ctx, value);
}
JSValue js_asm_control_arguments(JSAsmState *s)
{
    return js_build_arguments(s->ctx, s->argc, (JSValueConst *)s->argv);
}
JSValue js_asm_control_mapped_arguments(JSAsmState *s)
{
    return js_build_mapped_arguments(s->ctx, s->argc, (JSValueConst *)s->argv,
                                     s->sf, min_int(s->argc, s->b->arg_count));
}
JSValue *js_asm_control_current_function(JSAsmState *s) { return &s->sf->cur_func; }
JSValue js_asm_control_home_object(JSAsmState *s)
{
    JSObject *home = JS_VALUE_GET_OBJ(s->sf->cur_func)->u.func.home_object;
    return home ? JS_MKPTR(JS_TAG_OBJECT, home) : JS_UNDEFINED;
}
JSValue js_asm_control_null_proto(JSAsmState *s) { return JS_NewObjectProto(s->ctx, JS_NULL); }
JSValue js_asm_control_import_meta(JSAsmState *s) { return js_import_meta(s->ctx); }
void js_asm_control_bad_special(void) { abort(); }
JSValue js_asm_control_rest(JSAsmState *s, unsigned count, JSValue *values)
{
    return js_create_array(s->ctx, count, (JSValueConst *)values);
}
JSValue js_asm_control_call(JSAsmState *s, JSValue func, unsigned argc, JSValue *argv)
{
    s->sf->cur_pc = s->pc;
    return JS_CallInternal(s->ctx, func, JS_UNDEFINED, JS_UNDEFINED, argc, argv, 0);
}
JSValue js_asm_control_call_method(JSAsmState *s, JSValue func, JSValue receiver,
                                   unsigned argc, JSValue *argv)
{
    s->sf->cur_pc = s->pc;
    return JS_CallInternal(s->ctx, func, receiver, JS_UNDEFINED, argc, argv, 0);
}
JSValue js_asm_control_call_constructor(JSAsmState *s, JSValue func, JSValue new_target,
                                        unsigned argc, JSValue *argv)
{
    s->sf->cur_pc = s->pc;
    return JS_CallConstructorInternal(s->ctx, func, new_target, argc, argv, 0);
}
int js_asm_control_is_eval(JSAsmState *s, JSValue func)
{
    return js_same_value(s->ctx, func, s->ctx->eval_obj);
}
JSValue js_asm_control_eval_value(JSAsmState *s, JSValue source, int scope)
{
    s->sf->cur_pc = s->pc;
    return JS_EvalObject(s->ctx, JS_UNDEFINED, source,
                         JS_EVAL_TYPE_DIRECT, scope + ARG_SCOPE_END);
}
JSValue js_asm_control_apply(JSAsmState *s, unsigned magic, JSValue func, JSValue *args)
{
    s->sf->cur_pc = s->pc;
    return js_function_apply(s->ctx, func, 2, (JSValueConst *)args, magic);
}
JSValue *js_asm_control_build_args(JSAsmState *s, JSValue array, uint32_t *count)
{
    s->sf->cur_pc = s->pc;
    return build_arg_list(s->ctx, count, array);
}
void js_asm_control_free_args(JSAsmState *s, JSValue *args, unsigned count)
{
    free_arg_list(s->ctx, args, count);
}
JSValue js_asm_control_array(JSAsmState *s, unsigned count, JSValue *values)
{
    return js_create_array_free(s->ctx, count, values);
}
void js_asm_control_ctor_return_error(JSAsmState *s)
{
    JS_ThrowTypeError(s->caller_ctx, "derived class constructor must return an object or undefined");
}
void js_asm_control_not_ctor(JSAsmState *s)
{
    JS_ThrowTypeError(s->ctx, "class constructors must be invoked with 'new'");
}
JSValue js_asm_control_constructor_copy(JSAsmState *s, JSValue func, JSValue target,
                                         unsigned count, JSValue *argv)
{
    s->sf->cur_pc = s->pc;
    return JS_CallConstructor2(s->ctx, func, target, count, (JSValueConst *)argv);
}
int js_asm_control_check_brand(JSAsmState *s, JSValue object, JSValue brand)
{
    return JS_CheckBrand(s->ctx, object, brand);
}
void js_asm_control_brand_error(JSAsmState *s)
{
    JS_ThrowTypeError(s->ctx, "invalid brand on object");
}
int js_asm_control_add_brand(JSAsmState *s, JSValue object, JSValue brand)
{
    return JS_AddBrand(s->ctx, object, brand);
}
void js_asm_control_throw(JSAsmState *s, JSValue value)
{
    JS_Throw(s->ctx, value);
}
void js_asm_control_error_readonly(JSAsmState *s, JSAtom atom)
{ JS_ThrowTypeErrorReadOnly(s->ctx, JS_PROP_THROW, atom); }
void js_asm_control_error_redeclare(JSAsmState *s, JSAtom atom)
{ JS_ThrowSyntaxErrorVarRedeclaration(s->ctx, atom); }
void js_asm_control_error_uninitialized(JSAsmState *s, JSAtom atom)
{ JS_ThrowReferenceErrorUninitialized(s->ctx, atom); }
void js_asm_control_error_super(JSAsmState *s)
{ JS_ThrowReferenceError(s->ctx, "unsupported reference to 'super'"); }
void js_asm_control_error_iterator(JSAsmState *s)
{ JS_ThrowTypeError(s->ctx, "iterator does not have a throw method"); }
void js_asm_control_error_assignment(JSAsmState *s)
{ JS_ThrowReferenceError(s->ctx, "invalid assignment left-hand side"); }
void js_asm_control_error_kind(JSAsmState *s, unsigned kind)
{ JS_ThrowInternalError(s->ctx, "invalid throw var type %d", kind); }
JSValue js_asm_control_regexp(JSAsmState *s, JSValue pattern, JSValue compiled)
{
    return JS_NewRegexp(s->ctx, pattern, compiled);
}
JSValue js_asm_control_super(JSAsmState *s, JSValue object)
{
    s->sf->cur_pc = s->pc;
    return JS_GetPrototype(s->ctx, object);
}
JSValue js_asm_control_import(JSAsmState *s, JSValue name, JSValue options)
{
    s->sf->cur_pc = s->pc;
    return js_dynamic_import(s->ctx, name, options);
}
JSValue js_asm_control_suppressed(JSAsmState *s, JSValue previous, JSValue next)
{
    return js_new_suppressed_error(s->ctx, next, previous);
}
JSValue js_asm_control_get_exception(JSAsmState *s)
{
    return JS_GetException(s->ctx);
}
JSValue js_asm_control_dispose_call(JSAsmState *s, JSValue value, JSValue method)
{
    s->sf->cur_pc = s->pc;
    return JS_Call(s->ctx, method, value, 0, NULL);
}
JSValue js_asm_control_using_method(JSAsmState *s, unsigned hint, JSValue value)
{
    JSValue method;
    s->sf->cur_pc = s->pc;
    if (js_op_using_check(s->ctx, value, hint, &method)) return JS_EXCEPTION;
    return method;
}
