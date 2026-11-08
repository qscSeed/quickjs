/* Fail closed when a C layout or bitfield changes. No hot-path checks. */
#define ASM_OFFSET(type, field, offset) \
    _Static_assert(offsetof(type, field) == offset, "assembly layout " #type "." #field)
ASM_OFFSET(JSObject, class_id, JS_ASM_OBJECT_CLASS);
ASM_OFFSET(JSObject, weakref_count, JS_ASM_OBJECT_FLAGS + 4);
ASM_OFFSET(JSObject, shape, JS_ASM_OBJECT_SHAPE);
ASM_OFFSET(JSObject, prop, JS_ASM_OBJECT_PROP);
ASM_OFFSET(JSObject, u.array.u1.size, JS_ASM_ARRAY_CAPACITY);
ASM_OFFSET(JSObject, u.array.u.values, JS_ASM_ARRAY_VALUES);
ASM_OFFSET(JSObject, u.array.count, JS_ASM_ARRAY_COUNT);
ASM_OFFSET(JSShape, prop_hash_mask, JS_ASM_SHAPE_HASH_MASK);
ASM_OFFSET(JSShape, proto, JS_ASM_SHAPE_PROTO);
ASM_OFFSET(JSShape, hash_table, JS_ASM_SHAPE_HASH_TABLE);
ASM_OFFSET(JSShapeProperty, atom, 4);
ASM_OFFSET(JSAsmState, var_refs, JS_ASM_STATE_VAR_REFS);
ASM_OFFSET(JSVarRef, pvalue, JS_ASM_VAR_REF_PVALUE);
#undef ASM_OFFSET
_Static_assert(sizeof(JSShape) == JS_ASM_SHAPE_SIZE, "assembly shape size");
_Static_assert(sizeof(JSShapeProperty) == 8 && sizeof(JSProperty) == 16,
               "assembly property stride");
_Static_assert(JS_CLASS_ARRAY == JS_ASM_CLASS_ARRAY &&
               JS_PROP_TMASK == JS_ASM_PROP_TMASK &&
               JS_PROP_WRITABLE == JS_ASM_PROP_WRITABLE &&
               (JS_PROP_TMASK | JS_PROP_WRITABLE | JS_PROP_LENGTH) == JS_ASM_PROP_WRITE_MASK,
               "assembly property flags");

/* offsetof cannot address bitfields. Verify their storage independently of
   NDEBUG; compilers fold the successful checks away for this fixed layout. */
static void __attribute__((constructor)) js_asm_validate_bitfields(void)
{
    JSObject object = {0};
    JSShapeProperty property = {0};
    uint32_t bits;
    object.is_std_array_prototype = 1;
    if (((uint8_t *)&object)[JS_ASM_OBJECT_FLAGS] != 1) abort();
    object.is_std_array_prototype = 0;
    object.extensible = 1;
    if (((uint8_t *)&object)[JS_ASM_OBJECT_FLAGS] != 2) abort();
    object.extensible = 0;
    object.is_exotic = 1;
    if (((uint8_t *)&object)[JS_ASM_OBJECT_FLAGS] != 8) abort();
    object.is_exotic = 0;
    object.fast_array = 1;
    if (((uint8_t *)&object)[JS_ASM_OBJECT_FLAGS] != 16) abort();
    object.fast_array = 0;
    object.is_HTMLDDA = 1;
    if (((uint8_t *)&object)[JS_ASM_OBJECT_HTMLDDA] != 1) abort();
    property.hash_next = (1u << 26) - 1;
    memcpy(&bits, &property, sizeof(bits));
    if (bits != 0x03ffffff) abort();
    property.hash_next = 0;
    property.flags = 63;
    memcpy(&bits, &property, sizeof(bits));
    if (bits != 0xfc000000) abort();
}
