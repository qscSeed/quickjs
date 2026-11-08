/* Binding services for native handlers. No bytecode decoding or dispatch. */
void js_asm_binding_tdz(JSAsmState *s, unsigned idx, unsigned is_ref)
{
    JS_ThrowReferenceErrorUninitialized2(s->b->realm, s->b, idx, is_ref);
}
void js_asm_binding_tdz_this(JSAsmState *s, unsigned idx)
{
    JS_ThrowReferenceErrorUninitialized2(s->caller_ctx, s->b, idx, FALSE);
}
void js_asm_binding_init_error(JSAsmState *s)
{
    JS_ThrowReferenceError(s->b->realm, "'this' can be initialized only once");
}

/* Metadata only: bit 0 ref const, bit 1 ref lexical, bit 2 closure lexical.
 * The two-word result is returned in x0/x1 by AAPCS64. */
typedef struct JSAsmBindingInfo {
    JSValue *cell;
    uint64_t flags;
} JSAsmBindingInfo;
_Static_assert(sizeof(JSAsmBindingInfo) == 16, "binding metadata ABI");
_Static_assert(offsetof(JSAsmBindingInfo, flags) == 8, "binding flags ABI");
JSAsmBindingInfo js_asm_binding_info(JSAsmState *s, unsigned idx)
{
    JSVarRef *r = s->var_refs[idx];
    JSAsmBindingInfo info = { r->pvalue, (uint64_t)r->is_const |
        ((uint64_t)r->is_lexical << 1) |
        ((uint64_t)s->b->closure_var[idx].is_lexical << 2) };
    return info;
}
JSValue js_asm_binding_global_get(JSAsmState *s, unsigned idx, unsigned must_exist)
{
    s->sf->cur_pc = s->pc;
    return JS_GetPropertyInternal(s->b->realm, s->b->realm->global_obj,
        s->b->closure_var[idx].var_name, s->b->realm->global_obj, must_exist);
}
void js_asm_binding_uninitialized(JSAsmState *s, unsigned idx)
{
    JS_ThrowReferenceErrorUninitialized(s->b->realm, s->b->closure_var[idx].var_name);
}
void js_asm_binding_readonly(JSAsmState *s, unsigned idx)
{
    JS_ThrowTypeErrorReadOnly(s->b->realm, JS_PROP_THROW, s->b->closure_var[idx].var_name);
}
void js_asm_binding_undefined(JSAsmState *s, unsigned idx)
{
    JS_ThrowReferenceErrorNotDefined(s->b->realm, s->b->closure_var[idx].var_name);
}
int js_asm_binding_global_has(JSAsmState *s, unsigned idx)
{
    s->sf->cur_pc = s->pc;
    return JS_HasProperty(s->b->realm, s->b->realm->global_obj, s->b->closure_var[idx].var_name);
}
int js_asm_binding_strict(JSAsmState *s)
{
    return is_strict_mode(s->b->realm);
}
int js_asm_binding_global_set(JSAsmState *s, unsigned idx, JSValue value)
{
    s->sf->cur_pc = s->pc;
    return JS_SetPropertyInternal(s->b->realm, s->b->realm->global_obj,
        s->b->closure_var[idx].var_name, value, s->b->realm->global_obj, JS_PROP_THROW_STRICT);
}

JSVarRef **js_asm_binding_close_slot(JSAsmState *s, unsigned idx)
{
    return &s->sf->var_refs[s->b->vardefs[s->b->arg_count + idx].var_ref_idx];
}

void js_asm_binding_close(JSAsmState *s, JSVarRef *ref)
{
    close_var_ref(s->b->realm->rt, s->sf, ref);
}

JSValue js_asm_binding_null_object(JSAsmState *s)
{
    return JS_NewObjectProto(s->b->realm, JS_NULL);
}
JSVarRef *js_asm_binding_capture(JSAsmState *s, unsigned idx, unsigned is_arg)
{
    return get_var_ref(s->b->realm, s->sf, idx, is_arg);
}
JSVarRef *js_asm_binding_existing_ref(JSAsmState *s, unsigned idx)
{
    return s->var_refs[idx];
}
JSVarRef **js_asm_binding_add_ref_property(JSAsmState *s, JSObject *obj, JSAtom atom)
{
    JSProperty *pr = add_property(s->b->realm, obj, atom, JS_PROP_WRITABLE | JS_PROP_VARREF);
    return pr ? &pr->u.var_ref : NULL;
}
void js_asm_binding_free_ref(JSAsmState *s, JSVarRef *ref)
{
    free_var_ref(s->b->realm->rt, ref);
}

JSValue js_asm_binding_atom_value(JSAsmState *s, JSAtom atom)
{
    return JS_AtomToValue(s->b->realm, atom);
}

int js_asm_binding_global_ref(JSAsmState *s, JSAtom atom, JSValue *output)
{
    s->sf->cur_pc = s->pc;
    return JS_GetGlobalVarRef(s->b->realm, atom, output);
}
