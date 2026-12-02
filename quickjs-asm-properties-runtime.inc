/* Narrow runtime APIs for generated property handlers. Opcode stack access,
 * ownership transitions, branches and descriptor choices live in handler IR. */
_Static_assert(JS_TAG_OBJECT == -1 && JS_TAG_STRING == JS_ASM_TAG_STRING &&
               JS_TAG_SYMBOL == JS_ASM_TAG_SYMBOL && JS_TAG_EXCEPTION == 6,
               "native property value tags");
_Static_assert((JS_PROP_HAS_CONFIGURABLE | JS_PROP_CONFIGURABLE |
                JS_PROP_HAS_ENUMERABLE | JS_PROP_THROW) == 0x4501 &&
               (JS_PROP_HAS_VALUE | JS_PROP_HAS_WRITABLE | JS_PROP_WRITABLE) == 0x2202 &&
               JS_PROP_HAS_GET == 0x800 && JS_PROP_HAS_SET == 0x1000 &&
               JS_PROP_ENUMERABLE == 4,
               "native method descriptor flags");

JSValue js_asm_prop_push_atom_value(JSAsmState *s, uint32_t atom)
{ return JS_AtomToValue(s->b->realm, atom); }

JSValue js_asm_prop_private_symbol(JSAsmState *s, uint32_t atom)
{ return JS_NewSymbolFromAtom(s->b->realm, atom, JS_ATOM_TYPE_PRIVATE); }

JSValue js_asm_prop_object(JSAsmState *s, uint32_t atom)
{ return JS_NewObject(s->b->realm); }

JSValue js_asm_prop_push_empty_string(JSAsmState *s, uint32_t atom)
{ return JS_AtomToString(s->b->realm, JS_ATOM_empty_string); }

/* Value-based runtime APIs: no VM stack access or opcode algorithms. */
uint32_t js_asm_ic_named_miss(JSAsmState *s, uint32_t atom, uint32_t pc_back)
{
    const uint8_t *pc = s->pc - pc_back;
    js_ic_named_record(s->b->realm->rt, s->b, pc - s->b->byte_code_buf,
                      s->sp[-1], atom, FALSE);
    return atom;
}

int js_asm_ic_set(JSAsmState *s, JSValue obj, uint32_t atom, JSValue value, JSValue receiver)
{
    JSContext *ctx = s->b->realm;
    uint32_t pc_offset = s->pc - s->b->byte_code_buf - 9;
    js_ic_named_record(ctx->rt, s->b, pc_offset,
                      obj, atom, TRUE);
    JSICStoreObservation observation = js_ic_store_begin(ctx, pc_offset, obj, atom, FALSE);
    s->sf->cur_pc = s->pc;
    int result = JS_SetPropertyInternal(ctx, obj, atom, value, receiver, JS_PROP_THROW_STRICT);
    js_ic_store_end(ctx, s->b, &observation, obj, atom, result);
    return result;
}

/* Borrows every VM owner. Zero reports an exception; one declines before any
 * mutation; otherwise returns an initialized, receiver-owned property slot.
 * Publication and all operand releases are generated IR. */
uintptr_t js_asm_store_transition(JSAsmState *s, JSValue obj, JSICHandler *handler)
{
    s->sf->cur_pc = s->pc;
    return js_ic_store_allocate(s->b->realm, obj, handler);
}

#ifdef CONFIG_ASM_PROTO_LOOKUP_TEST
static uint64_t js_asm_test_field_get_calls[3];
#endif
JSValue js_asm_rt_get(JSAsmState *s, JSValue obj, uint32_t atom, JSValue receiver)
{
#ifdef CONFIG_ASM_PROTO_LOOKUP_TEST
    int tag=JS_VALUE_GET_TAG(receiver);
    unsigned group=(tag==JS_TAG_STRING||tag==JS_TAG_STRING_ROPE)?0:(tag==JS_TAG_OBJECT&&JS_VALUE_GET_OBJ(receiver)->class_id==JS_CLASS_ARRAY)?1:2;
    js_asm_test_field_get_calls[group]++;
#endif
    s->sf->cur_pc = s->pc;
    return JS_GetPropertyInternal(s->b->realm, obj, atom, receiver, FALSE);
}

#ifdef CONFIG_ASM_GETTER_TEST
static uint64_t js_asm_test_getter_calls[2];
#endif

/* The IR lookup already selected and retained this actual accessor. */
JSValue js_asm_rt_call_getter(JSAsmState *s, JSValue getter, JSValue receiver)
{
    JSContext *ctx = s->b->realm;
    JSObject *p = JS_VALUE_GET_OBJ(getter);
#ifdef CONFIG_ASM_GETTER_TEST
    js_asm_test_getter_calls[p->class_id == JS_CLASS_C_FUNCTION ? 0 : 1]++;
#endif
    s->sf->cur_pc = s->pc;
    if (p->class_id == JS_CLASS_C_FUNCTION) {
        if (js_poll_interrupts(ctx))
            return JS_EXCEPTION;
        return js_call_c_function(ctx, getter, receiver, 0, NULL, 0);
    }
    return JS_Call(ctx, getter, receiver, 0, NULL);
}

JSValue js_asm_rt_length(JSAsmState *s, JSValue obj)
{
    s->sf->cur_pc = s->pc;
    return JS_GetProperty(s->b->realm, obj, JS_ATOM_length);
}

int js_asm_rt_set(JSAsmState *s, JSValue obj, uint32_t atom, JSValue val, JSValue receiver)
{
    s->sf->cur_pc = s->pc;
    return JS_SetPropertyInternal(s->b->realm, obj, atom, val, receiver, JS_PROP_THROW_STRICT);
}

/* Keep conversion/learning owners in their own C frame. Integer array and
 * TypedArray services must not save these registers before their tail call. */
static no_inline JSValue js_asm_ic_get_key(JSAsmState *s, JSValue obj, JSValue key,
                                         JSContext *ctx)
{
    JSAtom atom = JS_ValueToAtom(ctx, key);
    JS_FreeValue(ctx, key);
    if (atom == JS_ATOM_NULL)
        return JS_EXCEPTION;
    js_ic_keyed_record(ctx->rt, s->b, s->pc - s->b->byte_code_buf - 5,
                       obj, atom, FALSE);
    JSValue result = JS_GetProperty(ctx, obj, atom);
    JS_FreeAtom(ctx, atom);
    return result;
}

#ifdef CONFIG_ASM_TYPED_STORE_TEST
static unsigned js_asm_test_get_key_calls;
#endif
JSValue js_asm_rt_get_key(JSAsmState *s, JSValue obj, JSValue key)
{
#ifdef CONFIG_ASM_TYPED_STORE_TEST
    js_asm_test_get_key_calls++;
#endif
    JSContext *ctx = s->b->realm;
    s->sf->cur_pc = s->pc;
    /* Integer array/TypedArray services keep their existing specialized APIs.
     * All other object cases already normalize the key in their slow path.
     * Do it once, then classify without invoking user code a second time. */
    if (JS_IsObject(obj) && (JS_VALUE_GET_TAG(key) != JS_TAG_INT ||
                            JS_VALUE_GET_OBJ(obj)->class_id == JS_CLASS_OBJECT))
        return js_asm_ic_get_key(s, obj, key, ctx);
    return JS_GetPropertyValue(ctx, obj, key);
}

static no_inline int js_asm_ic_set_key(JSAsmState *s, JSValue obj, JSValue key,
                                     JSValue val, JSContext *ctx)
{
    JSAtom atom = JS_ValueToAtom(ctx, key);
    JS_FreeValue(ctx, key);
    if (atom == JS_ATOM_NULL) {
        JS_FreeValue(ctx, val);
        return -1;
    }
    js_ic_keyed_record(ctx->rt, s->b, s->pc - s->b->byte_code_buf - 5,
                       obj, atom, TRUE);
    JSICStoreObservation observation = js_ic_store_begin(ctx,
        s->pc - s->b->byte_code_buf - 5, obj, atom, TRUE);
    int result = JS_SetPropertyInternal(ctx, obj, atom, val, obj, JS_PROP_THROW_STRICT);
    js_ic_store_end(ctx, s->b, &observation, obj, atom, result);
    JS_FreeAtom(ctx, atom);
    return result;
}

#ifdef CONFIG_ASM_TYPED_STORE_TEST
static unsigned js_asm_test_set_key_calls;
#endif
int js_asm_rt_set_key(JSAsmState *s, JSValue obj, JSValue key, JSValue val)
{
#ifdef CONFIG_ASM_TYPED_STORE_TEST
    js_asm_test_set_key_calls++;
#endif
    JSContext *ctx = s->b->realm;
    s->sf->cur_pc = s->pc;
    if (JS_IsObject(obj) && (JS_VALUE_GET_TAG(key) != JS_TAG_INT ||
                            JS_VALUE_GET_OBJ(obj)->class_id == JS_CLASS_OBJECT))
        return js_asm_ic_set_key(s, obj, key, val, ctx);
    return JS_SetPropertyValue(ctx, obj, key, val, JS_PROP_THROW_STRICT);
}

JSValue js_asm_rt_object(JSAsmState *s, JSValue val)
{
    s->sf->cur_pc = s->pc;
    return JS_ToObject(s->b->realm, val);
}

JSValue js_asm_rt_key(JSAsmState *s, JSValue val)
{
    s->sf->cur_pc = s->pc;
    return JS_ToPropertyKey(s->b->realm, val);
}

void js_asm_rt_null_property(JSAsmState *s)
{
    s->sf->cur_pc = s->pc;
    JS_ThrowTypeError(s->b->realm, "value has no property");
}

JSValue js_asm_rt_get_private(JSAsmState *s, JSValue obj, JSValue field)
{
    s->sf->cur_pc = s->pc;
    return JS_GetPrivateField(s->b->realm, obj, field);
}

int js_asm_rt_set_private(JSAsmState *s, JSValue obj, JSValue field, JSValue val)
{
    s->sf->cur_pc = s->pc;
    return JS_SetPrivateField(s->b->realm, obj, field, val);
}

int js_asm_rt_define_private(JSAsmState *s, JSValue obj, JSValue field, JSValue val)
{
    s->sf->cur_pc = s->pc;
    return JS_DefinePrivateField(s->b->realm, obj, field, val);
}

#ifdef CONFIG_ASM_DEFINE_PLAIN_TEST
static uint64_t js_asm_test_define_plain[3];
#endif
int js_asm_rt_define(JSAsmState *s, JSValue obj, uint32_t atom, JSValue val)
{
    s->sf->cur_pc = s->pc;
#if QJS_ASM_DEFINE_PLAIN
    /* define_field always supplies a complete writable, enumerable,
     * configurable data descriptor. Ordinary objects need neither exotic
     * dispatch nor descriptor conversion when adding such a property. Keep
     * shape transitions/allocation in add_property, including its prototype
     * bookkeeping and failure behavior. The incoming value is owned. */
    if (JS_IsObject(obj)) {
        JSObject *p = JS_VALUE_GET_OBJ(obj);
        if (p->class_id == JS_CLASS_OBJECT && !p->is_exotic) {
            JSProperty *pr;
            JSShapeProperty *prs = find_own_property(&pr, p, atom);
            if (prs && prs->flags == JS_PROP_C_W_E) {
#ifdef CONFIG_ASM_DEFINE_PLAIN_TEST
                js_asm_test_define_plain[1]++;
#endif
                /* Unlike ordinary assignment, JS_DefineProperty releases the
                 * old value before replacing the slot. Preserve that order
                 * for native finalizers observing C memory. */
                JS_FreeValue(s->b->realm, pr->u.value);
                pr->u.value = val;
                return TRUE;
            }
            if (!prs && p->extensible) {
#ifdef CONFIG_ASM_DEFINE_PLAIN_TEST
                js_asm_test_define_plain[0]++;
#endif
                pr = add_property(s->b->realm, p, atom, JS_PROP_C_W_E);
                if (unlikely(!pr)) {
                    JS_FreeValue(s->b->realm, val);
                    return -1;
                }
                pr->u.value = val;
                return TRUE;
            }
        }
    }
#endif
#ifdef CONFIG_ASM_DEFINE_PLAIN_TEST
    js_asm_test_define_plain[2]++;
#endif
    return JS_DefinePropertyValue(s->b->realm, obj, atom, val, JS_PROP_C_W_E | JS_PROP_THROW);
}

int js_asm_rt_name(JSAsmState *s, JSValue obj, uint32_t atom)
{
    s->sf->cur_pc = s->pc;
    return JS_DefineObjectName(s->b->realm, obj, atom, JS_PROP_CONFIGURABLE);
}

int js_asm_rt_name_key(JSAsmState *s, JSValue obj, JSValue key)
{
    s->sf->cur_pc = s->pc;
    return JS_DefineObjectNameComputed(s->b->realm, obj, key, JS_PROP_CONFIGURABLE);
}

int js_asm_rt_prototype(JSAsmState *s, JSValue obj, JSValue proto)
{
    s->sf->cur_pc = s->pc;
    return JS_SetPrototypeInternal(s->b->realm, obj, proto, TRUE);
}

void js_asm_rt_home(JSAsmState *s, JSValue method, JSValue home)
{
    s->sf->cur_pc = s->pc;
    js_method_set_home_object(s->b->realm, method, home);
}

int js_asm_rt_define_key(JSAsmState *s, JSValue obj, JSValue key, JSValue val)
{
    s->sf->cur_pc = s->pc;
    return JS_DefinePropertyValueValue(s->b->realm, obj, key, val, JS_PROP_C_W_E | JS_PROP_THROW);
}

int js_asm_rt_delete_global(JSAsmState *s, uint32_t atom)
{
    s->sf->cur_pc = s->pc;
    return JS_DeleteGlobalVar(s->b->realm, atom);
}

uint32_t js_asm_rt_atom(JSAsmState *s, JSValue val)
{
    s->sf->cur_pc = s->pc;
    return JS_ValueToAtom(s->b->realm, val);
}

void js_asm_rt_free_atom(JSAsmState *s, uint32_t atom)
{
    s->sf->cur_pc = s->pc;
    JS_FreeAtom(s->b->realm, atom);
}

int js_asm_rt_has(JSAsmState *s, JSValue obj, uint32_t atom)
{
    s->sf->cur_pc = s->pc;
    return JS_HasProperty(s->b->realm, obj, atom);
}

int js_asm_rt_own(JSAsmState *s, JSValue obj, uint32_t atom)
{
    s->sf->cur_pc = s->pc;
    JSProperty *pr; return find_own_property(&pr, JS_VALUE_GET_OBJ(obj), atom) != NULL;
}

int js_asm_rt_brand(JSAsmState *s, JSValue obj, JSValue method)
{
    s->sf->cur_pc = s->pc;
    return JS_CheckBrand(s->b->realm, obj, method);
}

int js_asm_rt_instance(JSAsmState *s, JSValue obj, JSValue constructor)
{
    s->sf->cur_pc = s->pc;
    return JS_IsInstanceOf(s->b->realm, obj, constructor);
}

int js_asm_rt_delete(JSAsmState *s, JSValue obj, uint32_t atom)
{
    s->sf->cur_pc = s->pc;
    return JS_DeleteProperty(s->b->realm, obj, atom, JS_PROP_THROW_STRICT);
}

void js_asm_rt_bad_in(JSAsmState *s)
{
    s->sf->cur_pc = s->pc;
    JS_ThrowTypeError(s->b->realm, "invalid 'in' operand");
}

void js_asm_rt_bad_object(JSAsmState *s)
{
    s->sf->cur_pc = s->pc;
    JS_ThrowTypeErrorNotAnObject(s->b->realm);
}

void js_asm_rt_undefined_ref(JSAsmState *s, uint32_t atom)
{
    s->sf->cur_pc = s->pc;
    JS_ThrowReferenceErrorNotDefined(s->b->realm, atom);
}

int js_asm_rt_strict(JSAsmState *s)
{
    s->sf->cur_pc = s->pc;
    return is_strict_mode(s->b->realm);
}

JSValue js_asm_rt_global(JSAsmState *s)
{
    s->sf->cur_pc = s->pc;
    return s->b->realm->global_obj;
}

int js_asm_rt_class(JSAsmState *s, JSValue *top, uint32_t atom, uint32_t flags, int computed)
{
    s->sf->cur_pc = s->pc;
    return js_op_define_class(s->b->realm, top, atom, flags, s->var_refs, s->sf, computed);
}

int js_asm_rt_append(JSAsmState *s, JSValue *top)
{
    s->sf->cur_pc = s->pc;
    return js_append_enumerate(s->b->realm, top);
}

int js_asm_rt_copy(JSAsmState *s, JSValue target, JSValue source, JSValue excluded)
{
    s->sf->cur_pc = s->pc;
    return JS_CopyDataProperties(s->b->realm, target, source, excluded, 0);
}

int js_asm_rt_method_properties(JSAsmState *s, JSValue method, uint32_t atom, uint32_t flags, JSValue obj)
{
    s->sf->cur_pc = s->pc;
    return js_method_set_properties(s->b->realm, method, atom, flags, obj);
}

int js_asm_rt_descriptor_value(JSAsmState *s, JSValue obj, uint32_t atom, JSValue method, uint32_t flags)
{
    s->sf->cur_pc = s->pc;
    return JS_DefineProperty(s->b->realm, obj, atom, method, JS_UNDEFINED, JS_UNDEFINED, flags);
}

int js_asm_rt_descriptor_getter(JSAsmState *s, JSValue obj, uint32_t atom, JSValue method, uint32_t flags)
{
    s->sf->cur_pc = s->pc;
    return JS_DefineProperty(s->b->realm, obj, atom, JS_UNDEFINED, method, JS_UNDEFINED, flags);
}

int js_asm_rt_descriptor_setter(JSAsmState *s, JSValue obj, uint32_t atom, JSValue method, uint32_t flags)
{
    s->sf->cur_pc = s->pc;
    return JS_DefineProperty(s->b->realm, obj, atom, JS_UNDEFINED, JS_UNDEFINED, method, flags);
}
