/* Fail closed when a C layout or bitfield changes. No hot-path checks. */
#define ASM_OFFSET(type, field, offset) \
    _Static_assert(offsetof(type, field) == offset, "assembly layout " #type "." #field)
_Static_assert((int)offsetof(JSMallocBlockHeader, ref_count) -
               (int)offsetof(JSMallocBlockHeader, user_data) == JS_ASM_REFCOUNT,
               "assembly allocation-header refcount");
_Static_assert(JS_TAG_OBJECT == JS_ASM_TAG_OBJECT &&
               JS_TAG_FLOAT64 == JS_ASM_TAG_FLOAT64 &&
               JS_TAG_EXCEPTION == JS_ASM_TAG_EXCEPTION, "generated fragment tags");
#ifdef CONFIG_ASM_AARCH64
_Static_assert(JS_CLASS_IR_BUILTIN == JS_ASM_CLASS_IR_BUILTIN, "IR builtin class");
ASM_OFFSET(JSObject, u.cfunc.ir_entry, JS_ASM_CFUNC_IR_ENTRY);
ASM_OFFSET(JSObject, u.cfunc.ir_function, JS_ASM_CFUNC_FUNCTION);
ASM_OFFSET(JSObject, u.cfunc.cproto, JS_ASM_CFUNC_CPROTO);
ASM_OFFSET(JSProperty, u.getset.getter, 0);
_Static_assert(JS_CLASS_C_FUNCTION == JS_ASM_CLASS_C_FUNCTION &&
               JS_CFUNC_getter == JS_ASM_CFUNC_GETTER &&
               JS_PROP_GETSET == JS_ASM_PROP_GETSET, "accessor ABI");
#ifndef DUMP_LEAKS
ASM_OFFSET(JSString, u.str8, JS_ASM_STRING_DATA);
ASM_OFFSET(JSString, u.str16, JS_ASM_STRING_DATA);
#endif
#endif
ASM_OFFSET(JSString, hash_next, JS_ASM_STRING_HASH_NEXT);
ASM_OFFSET(JSRuntime, atom_hash_size, JS_ASM_RT_ATOM_HASH_SIZE);
ASM_OFFSET(JSRuntime, atom_hash, JS_ASM_RT_ATOM_HASH);
ASM_OFFSET(JSRuntime, atom_array, JS_ASM_RT_ATOM_ARRAY);
ASM_OFFSET(JSObject, class_id, JS_ASM_OBJECT_CLASS);
ASM_OFFSET(JSObject, weakref_count, JS_ASM_OBJECT_FLAGS + 4);
ASM_OFFSET(JSObject, shape, JS_ASM_OBJECT_SHAPE);
ASM_OFFSET(JSObject, prop, JS_ASM_OBJECT_PROP);
ASM_OFFSET(JSObject, u.array.u1.size, JS_ASM_ARRAY_CAPACITY);
ASM_OFFSET(JSObject, u.array.u.values, JS_ASM_ARRAY_VALUES);
ASM_OFFSET(JSObject, u.array.count, JS_ASM_ARRAY_COUNT);
ASM_OFFSET(JSShape, prop_hash_mask, JS_ASM_SHAPE_HASH_MASK);
ASM_OFFSET(JSShape, proto, JS_ASM_SHAPE_PROTO);
ASM_OFFSET(JSShape, ic_shape_id, JS_ASM_SHAPE_ID);
ASM_OFFSET(JSShape, hash_table, JS_ASM_SHAPE_HASH_TABLE);
ASM_OFFSET(JSShapeProperty, atom, JS_ASM_SHAPE_PROP_ATOM);
ASM_OFFSET(JSAsmState, var_refs, JS_ASM_STATE_VAR_REFS);
ASM_OFFSET(JSVarRef, pvalue, JS_ASM_VAR_REF_PVALUE);
ASM_OFFSET(JSAsmState, b, JS_ASM_STATE_B);
_Static_assert(offsetof(JSFunctionCpoolHeader, feedback) - (int)sizeof(JSFunctionCpoolHeader) ==
               JS_ASM_CPOOL_FEEDBACK, "constant-pool feedback prefix");
ASM_OFFSET(JSFeedbackVector, bytecode_start, JS_ASM_FEEDBACK_CODE);
ASM_OFFSET(JSICFeedbackSlot, monomorphic, JS_ASM_IC_PRIMARY);
ASM_OFFSET(JSICFeedbackSlot, state, JS_ASM_IC_STATE);
ASM_OFFSET(JSICFeedbackSlot, count, JS_ASM_IC_COUNT);
ASM_OFFSET(JSICFeedbackSlot, polymorphic, JS_ASM_IC_POLY);
ASM_OFFSET(JSICHandler, shape_id, JS_ASM_IC_SHAPE);
ASM_OFFSET(JSICHandler, key, JS_ASM_IC_KEY);
ASM_OFFSET(JSRuntime, ic_mega, JS_ASM_RT_IC_MEGA);
ASM_OFFSET(JSICMegamorphicCache, primary[0], JS_ASM_MEGA_LOAD_PRIMARY);
ASM_OFFSET(JSICMegamorphicCache, primary[1], JS_ASM_MEGA_STORE_PRIMARY);
ASM_OFFSET(JSICMegamorphicCache, secondary[0], JS_ASM_MEGA_LOAD_SECONDARY);
ASM_OFFSET(JSICMegamorphicCache, secondary[1], JS_ASM_MEGA_STORE_SECONDARY);
_Static_assert(JS_IC_MEGA_PRIMARY_BITS == JS_ASM_MEGA_PRIMARY_BITS &&
               JS_IC_MEGA_SECONDARY_BITS == JS_ASM_MEGA_SECONDARY_BITS &&
               JS_IC_MEGA_CLASS_SHIFT == JS_ASM_MEGA_CLASS_SHIFT &&
               JS_IC_MEGA_KEY_SHIFT == JS_ASM_MEGA_KEY_SHIFT, "megamorphic hash geometry");
ASM_OFFSET(JSICHandler, property_index, JS_ASM_IC_INDEX);
ASM_OFFSET(JSICHandler, class_id, JS_ASM_IC_CLASS);
ASM_OFFSET(JSICHandler, kind, JS_ASM_IC_KIND);
ASM_OFFSET(JSICHandler, fast_guard, JS_ASM_IC_GUARD);
ASM_OFFSET(JSICHandler, validity, JS_ASM_IC_VALIDITY);
ASM_OFFSET(JSICValidityCell, valid, JS_ASM_IC_CELL_VALID);
ASM_OFFSET(JSICValidityCell, holder, JS_ASM_IC_CELL_HOLDER);
ASM_OFFSET(JSICValidityCell, transition_id, JS_ASM_IC_CELL_HOLDER);
_Static_assert(JS_IC_LOAD_PROTO_FIELD == JS_ASM_IC_LOAD_PROTO_FIELD &&
               JS_IC_LOAD_GETTER == JS_ASM_IC_LOAD_GETTER &&
               JS_IC_LOAD_MISSING == JS_ASM_IC_LOAD_MISSING &&
               JS_IC_TYPED_ARRAY_LENGTH == JS_ASM_IC_TYPED_ARRAY_LENGTH &&
               JS_IC_FALLBACK == JS_ASM_IC_FALLBACK, "prototype handler tags");
_Static_assert(sizeof(JSICHandler) == JS_ASM_IC_HANDLER_SIZE, "IC handler size");
_Static_assert(JS_IC_STORE_TRANSITION == JS_ASM_IC_STORE_TRANSITION && JS_CLASS_OBJECT == JS_ASM_CLASS_OBJECT &&
               JS_IC_LOAD_FIELD == JS_ASM_IC_LOAD_FIELD && JS_IC_STORE_FIELD == JS_ASM_IC_STORE_FIELD &&
               JS_IC_POLYMORPHIC == JS_ASM_IC_POLYMORPHIC && JS_IC_MEGAMORPHIC == JS_ASM_IC_MEGAMORPHIC &&
               JS_IC_GENERIC == JS_ASM_IC_GENERIC, "IC handler/state tags");
ASM_OFFSET(JSAsmState, sf, JS_ASM_STATE_SF);
ASM_OFFSET(JSAsmState, stack_buf, JS_ASM_STATE_STACK_BUF);
ASM_OFFSET(JSAsmState, parent, JS_ASM_PARENT);
ASM_OFFSET(JSAsmState, scratch, JS_ASM_SCRATCH);
ASM_OFFSET(JSFunctionBytecode, js_mode, JS_ASM_B_MODE);
ASM_OFFSET(JSFunctionBytecode, byte_code_buf, JS_ASM_B_CODE);
_Static_assert(offsetof(JSFunctionBytecode, ic_slot_count) + sizeof(uint32_t) ==
               offsetof(JSFunctionBytecode, byte_code_buf), "feedback count uses header padding");
ASM_OFFSET(JSFunctionBytecode, byte_code_len, JS_ASM_B_CODE_LEN);
ASM_OFFSET(JSFunctionBytecode, arg_count, JS_ASM_B_ARG_COUNT);
ASM_OFFSET(JSFunctionBytecode, var_count, JS_ASM_B_VAR_COUNT);
ASM_OFFSET(JSFunctionBytecode, stack_size, JS_ASM_B_STACK_SIZE);
ASM_OFFSET(JSFunctionBytecode, var_ref_count, JS_ASM_B_REF_COUNT);
ASM_OFFSET(JSFunctionBytecode, realm, JS_ASM_B_REALM);
ASM_OFFSET(JSFunctionBytecode, cpool, JS_ASM_B_CPOOL);
ASM_OFFSET(JSObject, u.func.function_bytecode, JS_ASM_OBJECT_B);
ASM_OFFSET(JSObject, u.func.var_refs, JS_ASM_OBJECT_VAR_REFS);
ASM_OFFSET(JSRuntime, stack_limit, JS_ASM_RT_STACK_LIMIT);
ASM_OFFSET(JSRuntime, current_stack_frame, JS_ASM_RT_CURRENT_FRAME);
ASM_OFFSET(JSContext, rt, JS_ASM_CTX_RT);
ASM_OFFSET(JSContext, class_proto, JS_ASM_CTX_CLASS_PROTO);
ASM_OFFSET(JSContext, interrupt_counter, JS_ASM_CTX_INTERRUPT);
_Static_assert(sizeof(JSAsmState) == 176 && sizeof(JSStackFrame) == 72,
               "assembly child frame sizes");
_Static_assert(sizeof(JSAsmState) == JS_ASM_ENTRY_STATE_SIZE &&
               JS_ASM_ENTRY_SAVE_BASE >= JS_ASM_ENTRY_STATE_SIZE &&
               JS_ASM_ENTRY_SAVE_BASE % 16 == 0 && JS_ASM_ENTRY_FRAME_SIZE % 16 == 0 &&
               JS_ASM_ENTRY_TRANSFER >= JS_ASM_ENTRY_SAVE_BASE + 96 &&
               JS_ASM_ENTRY_TRANSFER + 8 <= JS_ASM_ENTRY_FRAME_SIZE,
               "assembly entry owns its state and C transfer pointer");
_Static_assert(JS_CLASS_BYTECODE_FUNCTION == JS_ASM_CLASS_BYTECODE && JS_FUNC_NORMAL == 0,
               "assembly callable classes");
#define ASM_CLASS(name) _Static_assert(JS_CLASS_ ## name == JS_ASM_CLASS_ ## name, "assembly class " #name)
ASM_CLASS(UINT8C_ARRAY);
ASM_CLASS(STRING);
ASM_CLASS(INT8_ARRAY);
ASM_CLASS(UINT8_ARRAY);
ASM_CLASS(INT16_ARRAY);
ASM_CLASS(UINT16_ARRAY);
ASM_CLASS(INT32_ARRAY);
ASM_CLASS(UINT32_ARRAY);
ASM_CLASS(BIG_INT64_ARRAY);
ASM_CLASS(BIG_UINT64_ARRAY);
ASM_CLASS(FLOAT16_ARRAY);
ASM_CLASS(FLOAT32_ARRAY);
ASM_CLASS(FLOAT64_ARRAY);
#undef ASM_CLASS
ASM_OFFSET(JSStringRope, len, 0);
ASM_OFFSET(JSStringRope, left, JS_ASM_ROPE_LEFT);
ASM_OFFSET(JSStringRope, right, JS_ASM_ROPE_RIGHT);
ASM_OFFSET(JSStackFrame, cur_func, 8);
ASM_OFFSET(JSStackFrame, arg_buf, 24);
ASM_OFFSET(JSStackFrame, var_buf, 32);
ASM_OFFSET(JSStackFrame, var_refs, 40);
ASM_OFFSET(JSStackFrame, cur_pc, 48);
ASM_OFFSET(JSStackFrame, arg_count, 56);
ASM_OFFSET(JSStackFrame, js_mode, 60);
ASM_OFFSET(JSStackFrame, cur_sp, 64);

ASM_OFFSET(JSFeedbackVector, slots, JS_ASM_FEEDBACK_SLOTS);
ASM_OFFSET(JSFeedbackVector, slot_count, JS_ASM_FEEDBACK_COUNT);
_Static_assert(sizeof(JSICFeedbackSlot) == JS_ASM_IC_SLOT_SIZE, "feedback slot stride");

#undef ASM_OFFSET
_Static_assert(sizeof(JSShape) == JS_ASM_SHAPE_SIZE, "assembly shape size");
_Static_assert(sizeof(JSShapeProperty) == JS_ASM_SHAPE_PROP_SIZE && sizeof(JSProperty) == JS_ASM_VALUE_SIZE,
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
    JSFunctionBytecode bytecode = {0};
    JSString string = { .len = 13, .is_wide_char = 1 };
    memcpy(&bits, &string, sizeof(bits));
    if (bits != 0x8000000d) abort();
    bytecode.func_kind = 3;
    if (((uint8_t *)&bytecode)[JS_ASM_B_FLAGS] != 0x30) abort();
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
    object.ic_initial_key = 1;
    if (((uint8_t *)&object)[JS_ASM_OBJECT_HTMLDDA] != 3) abort();
    object.is_HTMLDDA = 0;
    if (((uint8_t *)&object)[JS_ASM_OBJECT_HTMLDDA] != 2) abort();
    object.ic_initial_key = 0;
    JSString atom_string = {0};
    atom_string.hash = 123;
    atom_string.atom_type = JS_ATOM_TYPE_SYMBOL;
    uint32_t atom_bits;
    memcpy(&atom_bits, (uint8_t *)&atom_string + JS_ASM_STRING_HASH, sizeof(atom_bits));
    if (atom_bits != (123u | (3u << 30))) abort();
    property.hash_next = (1u << 26) - 1;
    memcpy(&bits, &property, sizeof(bits));
    if (bits != 0x03ffffff) abort();
    property.hash_next = 0;
    property.flags = 63;
    memcpy(&bits, &property, sizeof(bits));
    if (bits != 0xfc000000) abort();
}

/* A child saves only the caller's hot pool pointer in existing header padding.
 * It is borrowed metadata; the function/frame owns the bytecode and pool. */
_Static_assert(JS_ASM_CHILD_CALLER_CPOOL >= JS_ASM_CHILD_SF + sizeof(JSStackFrame) &&
               JS_ASM_CHILD_CALLER_CPOOL + 8 <= JS_ASM_CHILD_SAVED_SP &&
               JS_ASM_CHILD_SAVED_SP + 8 == JS_ASM_CHILD_CONTINUE &&
               JS_ASM_CHILD_CONTINUE + 8 == JS_ASM_CHILD_HEADER,
               "overlapping assembly child return metadata");
