/* x29 is the root machine frame even while SP points at a JS child frame. */
.cfi_def_cfa x29, 128
HIDDEN js_asm_prop_object
HIDDEN js_asm_prop_private_symbol
HIDDEN js_asm_prop_push_atom_value
HIDDEN js_asm_prop_push_empty_string
HIDDEN js_asm_rt_append
HIDDEN js_asm_rt_atom
HIDDEN js_asm_rt_bad_in
HIDDEN js_asm_rt_bad_object
HIDDEN js_asm_rt_brand
HIDDEN js_asm_rt_class
HIDDEN js_asm_rt_copy
HIDDEN js_asm_rt_define
HIDDEN js_asm_rt_define_key
HIDDEN js_asm_rt_define_private
HIDDEN js_asm_rt_delete
HIDDEN js_asm_rt_delete_global
HIDDEN js_asm_rt_descriptor_getter
HIDDEN js_asm_rt_descriptor_setter
HIDDEN js_asm_rt_descriptor_value
HIDDEN js_asm_rt_free_atom
HIDDEN js_asm_rt_get
HIDDEN js_asm_rt_get_key
HIDDEN js_asm_rt_get_private
HIDDEN js_asm_rt_global
HIDDEN js_asm_rt_has
HIDDEN js_asm_rt_home
HIDDEN js_asm_rt_instance
HIDDEN js_asm_rt_key
HIDDEN js_asm_rt_length
HIDDEN js_asm_rt_method_properties
HIDDEN js_asm_rt_name
HIDDEN js_asm_rt_name_key
HIDDEN js_asm_rt_null_property
HIDDEN js_asm_rt_object
HIDDEN js_asm_rt_own
HIDDEN js_asm_rt_prototype
HIDDEN js_asm_rt_set
HIDDEN js_asm_rt_set_key
HIDDEN js_asm_rt_set_private
HIDDEN js_asm_rt_strict
HIDDEN js_asm_rt_undefined_ref
/* Native property handlers own stack values and ownership transitions. */
.macro PROPS_CALL target
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C \target
.endm
.macro PROPS_FREE offset
    ldp x1, x2, [JS_ASM_REG_SP, #\offset]
    RELEASE_VALUE
.endm
.macro PROPS_KEEP_RESULT_FREE offset
    ldp x5, x6, [JS_ASM_REG_SP, #\offset]
    tbz x6, #63, Lkeep_release_done\@
    ldur w9, [x5, #-4]
    subs w9, w9, #1
    stur w9, [x5, #-4]
    b.gt Lkeep_release_done\@
    stp x0, x1, [sp, #-16]!
    mov x1, x5
    mov x2, x6
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_destroy_value
    ldp x0, x1, [sp], #16
Lkeep_release_done\@:
.endm
.macro PROPS_DUP payload, tag
    tbz \tag, #63, Lprop_dup_done\@
    ldur w9, [\payload, #-4]
    add w9, w9, #1
    stur w9, [\payload, #-4]
Lprop_dup_done\@:
.endm
/* x9 = object, w3 = atom. Return x10 = value slot, w11 = flags.
 * x12 retains the shape on a miss. Only x9-x17 are scratch. */
.macro FIND_OWN_PROPERTY miss
    ldr x12, [x9, #JS_ASM_OBJECT_SHAPE]
    ldr w13, [x12, #JS_ASM_SHAPE_HASH_MASK]
    and w14, w3, w13
    add x16, x12, #JS_ASM_SHAPE_HASH_TABLE
    ldr w15, [x16, w14, uxtw #2]
    add w13, w13, #1
    add x14, x12, #JS_ASM_SHAPE_SIZE
    add x14, x14, x13, lsl #2
Lown_loop\@:
    cbz w15, \miss
    sub w15, w15, #1
    add x16, x14, x15, lsl #3
    ldr w17, [x16, #4]
    cmp w17, w3
    b.eq Lown_found\@
    ldr w15, [x16]
    and w15, w15, #0x03ffffff
    b Lown_loop\@
Lown_found\@:
    ldr w11, [x16]
    lsr w11, w11, #26
    ldr x10, [x9, #JS_ASM_OBJECT_PROP]
    add x10, x10, x15, lsl #4
.endm

/* Borrowed object/key, same dense-array fast path as GET_ARRAY_EL_INLINE.
 * Result is owned in x0/x1; failure leaves x1-x4 unchanged. */
.macro DENSE_ARRAY_GET miss, other
    cmn x2, #1
    b.ne \miss
    cbnz x4, \miss
    ldrh w9, [x1, #JS_ASM_OBJECT_CLASS]
    cmp w9, #JS_ASM_CLASS_ARRAY
    b.ne \other
    ldr w9, [x1, #JS_ASM_ARRAY_COUNT]
    cmp w3, w9
    b.hs \miss
    ldr x9, [x1, #JS_ASM_ARRAY_VALUES]
    add x9, x9, w3, uxtw #4
    ldp x0, x1, [x9]
    PROPS_DUP x0, x1
.endm

Lprop_put_field:
    ldr w3, [JS_ASM_REG_PC], #4
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    cmn x2, #1
    b.ne Lprop_put_field_slow
    mov x9, x1
    FIND_OWN_PROPERTY Lprop_put_field_slow
    tst w11, #(JS_ASM_PROP_TMASK | 8)
    b.ne Lprop_put_field_slow
    tbz w11, #1, Lprop_put_field_slow
    // set_value: publish the new owned value before releasing the old one.
    ldp x1, x2, [x10]
    ldp x4, x5, [JS_ASM_REG_SP, #-16]
    stp x4, x5, [x10]
    RELEASE_VALUE
    PROPS_FREE -32
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #32
    NEXT
Lprop_put_field_slow:
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    ldp x4, x5, [JS_ASM_REG_SP, #-16]
    mov x6, x1
    mov x7, x2
    PROPS_CALL js_asm_rt_set
    str w0, [sp, #-16]!
    PROPS_FREE -32
    ldr w0, [sp], #16
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #32
    tbnz w0, #31, Lexception
    NEXT


Lprop_get_private_field:
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    PROPS_CALL js_asm_rt_get_private
    PROPS_KEEP_RESULT_FREE -16
    PROPS_KEEP_RESULT_FREE -32
    stp x0, x1, [JS_ASM_REG_SP, #-32]
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    cmp x1, #6
    b.eq Lexception
    NEXT


Lprop_put_private_field:
    ldp x1, x2, [JS_ASM_REG_SP, #-48]
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    ldp x5, x6, [JS_ASM_REG_SP, #-32]
    PROPS_CALL js_asm_rt_set_private
    str w0, [sp, #-16]!
    PROPS_FREE -48
    PROPS_FREE -16
    ldr w0, [sp], #16
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #48
    tbnz w0, #31, Lexception
    NEXT


Lprop_define_private_field:
    ldp x1, x2, [JS_ASM_REG_SP, #-48]
    ldp x3, x4, [JS_ASM_REG_SP, #-32]
    ldp x5, x6, [JS_ASM_REG_SP, #-16]
    PROPS_CALL js_asm_rt_define_private
    str w0, [sp, #-16]!
    PROPS_FREE -32
    ldr w0, [sp], #16
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #32
    tbnz w0, #31, Lexception
    NEXT


Lprop_define_field:
    ldr w3, [JS_ASM_REG_PC], #4
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    ldp x4, x5, [JS_ASM_REG_SP, #-16]
    PROPS_CALL js_asm_rt_define
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    tbnz w0, #31, Lexception
    NEXT


Lprop_set_name:
    ldr w3, [JS_ASM_REG_PC], #4
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    PROPS_CALL js_asm_rt_name
    tbnz w0, #31, Lexception
    NEXT


Lprop_set_name_computed:
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    ldp x3, x4, [JS_ASM_REG_SP, #-32]
    PROPS_CALL js_asm_rt_name_key
    tbnz w0, #31, Lexception
    NEXT


Lprop_set_proto:
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    cmn x4, #1
    b.eq Lprop_set_proto_apply
    cmp x4, #2
    b.ne Lprop_set_proto_drop
Lprop_set_proto_apply:
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    PROPS_CALL js_asm_rt_prototype
    tbnz w0, #31, Lexception
Lprop_set_proto_drop:
    PROPS_FREE -16
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT


Lprop_set_home_object:
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    ldp x3, x4, [JS_ASM_REG_SP, #-32]
    PROPS_CALL js_asm_rt_home
    NEXT


Lprop_define_method:
    ldr w9, [JS_ASM_REG_PC], #4
    ldrb w10, [JS_ASM_REG_PC], #1
    str w9, [sp, #-16]!
    mov w11, #0x4501
    and w12, w10, #4
    orr w11, w11, w12
    and w10, w10, #3
    str w10, [sp, #8]
    cbnz w10, Lprop_method_literal_accessor
    mov w12, #0x2202
    orr w11, w11, w12
    b Lprop_method_literal_flags
Lprop_method_literal_accessor:
    cmp w10, #1
    mov w12, #0x800
    mov w13, #0x1000
    csel w12, w12, w13, eq
    orr w11, w11, w12
Lprop_method_literal_flags:
    str w11, [sp, #4]
    ldr w3, [sp]
    mov w4, w11
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    ldp x5, x6, [JS_ASM_REG_SP, #-32]
    PROPS_CALL js_asm_rt_method_properties
    tbnz w0, #31, Lprop_method_literal_cleanup
    ldr w3, [sp]
    ldr w6, [sp, #4]
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    ldp x4, x5, [JS_ASM_REG_SP, #-16]
    ldr w9, [sp, #8]
    cbz w9, Lprop_method_literal_value
    cmp w9, #1
    b.eq Lprop_method_literal_getter
    PROPS_CALL js_asm_rt_descriptor_setter
    b Lprop_method_literal_cleanup
Lprop_method_literal_getter:
    PROPS_CALL js_asm_rt_descriptor_getter
    b Lprop_method_literal_cleanup
Lprop_method_literal_value:
    PROPS_CALL js_asm_rt_descriptor_value
Lprop_method_literal_cleanup:
    str w0, [sp, #12]
    PROPS_FREE -16
    ldr w0, [sp, #12]
    add sp, sp, #16
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    tbnz w0, #31, Lexception
    NEXT

Lprop_define_method_computed:
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    PROPS_CALL js_asm_rt_atom
    cbz w0, Lexception
    mov w9, w0
    ldrb w10, [JS_ASM_REG_PC], #1
    str w9, [sp, #-16]!
    mov w11, #0x4501
    and w12, w10, #4
    orr w11, w11, w12
    and w10, w10, #3
    str w10, [sp, #8]
    cbnz w10, Lprop_method_computed_accessor
    mov w12, #0x2202
    orr w11, w11, w12
    b Lprop_method_computed_flags
Lprop_method_computed_accessor:
    cmp w10, #1
    mov w12, #0x800
    mov w13, #0x1000
    csel w12, w12, w13, eq
    orr w11, w11, w12
Lprop_method_computed_flags:
    str w11, [sp, #4]
    ldr w3, [sp]
    mov w4, w11
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    ldp x5, x6, [JS_ASM_REG_SP, #-48]
    PROPS_CALL js_asm_rt_method_properties
    tbnz w0, #31, Lprop_method_computed_cleanup
    ldr w3, [sp]
    ldr w6, [sp, #4]
    ldp x1, x2, [JS_ASM_REG_SP, #-48]
    ldp x4, x5, [JS_ASM_REG_SP, #-16]
    ldr w9, [sp, #8]
    cbz w9, Lprop_method_computed_value
    cmp w9, #1
    b.eq Lprop_method_computed_getter
    PROPS_CALL js_asm_rt_descriptor_setter
    b Lprop_method_computed_cleanup
Lprop_method_computed_getter:
    PROPS_CALL js_asm_rt_descriptor_getter
    b Lprop_method_computed_cleanup
Lprop_method_computed_value:
    PROPS_CALL js_asm_rt_descriptor_value
Lprop_method_computed_cleanup:
    str w0, [sp, #12]
    PROPS_FREE -16
    ldr w1, [sp]
    PROPS_CALL js_asm_rt_free_atom
    PROPS_FREE -32
    ldr w0, [sp, #12]
    add sp, sp, #16
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #32
    tbnz w0, #31, Lexception
    NEXT

Lprop_define_class:
    ldr w2, [JS_ASM_REG_PC], #4
    ldrb w3, [JS_ASM_REG_PC], #1
    mov w4, #0
    mov x1, JS_ASM_REG_SP
    PROPS_CALL js_asm_rt_class
    tbnz w0, #31, Lexception
    NEXT

Lprop_define_class_computed:
    ldr w2, [JS_ASM_REG_PC], #4
    ldrb w3, [JS_ASM_REG_PC], #1
    mov w4, #1
    mov x1, JS_ASM_REG_SP
    PROPS_CALL js_asm_rt_class
    tbnz w0, #31, Lexception
    NEXT

Lprop_get_array_el3:
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    DENSE_ARRAY_GET Lprop_get_array_el3_slow, Lprop_get_array_el3_typed
Lprop_get_array_el3_result:
    stp x0, x1, [JS_ASM_REG_SP], #16
    NEXT
Lprop_get_array_el3_typed:
    adr x16, Lprop_get_array_el3_slow
    adr x17, Lprop_get_array_el3_result
    b Ltyped_array_get
Lprop_get_array_el3_slow:
    ldur x9, [JS_ASM_REG_SP, #-8]
    cbz x9, Lprop_get_array_el3_read
    cmn x9, #-JS_ASM_TAG_STRING
    b.eq Lprop_get_array_el3_read
    cmn x9, #-JS_ASM_TAG_SYMBOL
    b.eq Lprop_get_array_el3_read
    ldur x9, [JS_ASM_REG_SP, #-24]
    cmp x9, #2
    b.eq Lprop_get_array_el3_null
    cmp x9, #3
    b.eq Lprop_get_array_el3_null
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    PROPS_CALL js_asm_rt_key
    cmp x1, #6
    b.eq Lexception
    PROPS_KEEP_RESULT_FREE -16
    stp x0, x1, [JS_ASM_REG_SP, #-16]
Lprop_get_array_el3_read:
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    PROPS_DUP x3, x4
    PROPS_CALL js_asm_rt_get_key
    cmp x1, #6
    b.eq Lexception
    stp x0, x1, [JS_ASM_REG_SP], #16
    NEXT
Lprop_get_array_el3_null:
    PROPS_CALL js_asm_rt_null_property
    b Lexception


Lprop_get_ref_value:
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    PROPS_CALL js_asm_rt_atom
    cbz w0, Lexception
    str w0, [sp, #-32]!
    ldur x9, [JS_ASM_REG_SP, #-24]
    cmp x9, #3
    b.eq Lprop_get_ref_undefined
    mov w3, w0
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    PROPS_CALL js_asm_rt_has
    tbnz w0, #31, Lprop_get_ref_error
    cbnz w0, Lprop_get_ref_read
    PROPS_CALL js_asm_rt_strict
    cbnz w0, Lprop_get_ref_undefined
    mov x0, #0
    mov x1, #3
    b Lprop_get_ref_result
Lprop_get_ref_read:
    ldr w3, [sp]
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    mov x4, x1
    mov x5, x2
    PROPS_CALL js_asm_rt_get
Lprop_get_ref_result:
    stp x0, x1, [sp, #16]
    ldr w1, [sp]
    PROPS_CALL js_asm_rt_free_atom
    ldp x0, x1, [sp, #16]
    add sp, sp, #32
    cmp x1, #6
    b.eq Lexception
    stp x0, x1, [JS_ASM_REG_SP], #16
    NEXT
Lprop_get_ref_undefined:
    ldr w1, [sp]
    PROPS_CALL js_asm_rt_undefined_ref
Lprop_get_ref_error:
    ldr w1, [sp]
    PROPS_CALL js_asm_rt_free_atom
    add sp, sp, #32
    b Lexception

Lprop_get_super_value:
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    PROPS_CALL js_asm_rt_atom
    cbz w0, Lexception
    str w0, [sp, #-32]!
    mov w3, w0
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    ldp x4, x5, [JS_ASM_REG_SP, #-48]
    PROPS_CALL js_asm_rt_get
    stp x0, x1, [sp, #16]
    ldr w1, [sp]
    PROPS_CALL js_asm_rt_free_atom
    ldp x0, x1, [sp, #16]
    add sp, sp, #32
    cmp x1, #6
    b.eq Lexception
    PROPS_KEEP_RESULT_FREE -16
    PROPS_KEEP_RESULT_FREE -32
    PROPS_KEEP_RESULT_FREE -48
    stp x0, x1, [JS_ASM_REG_SP, #-48]
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #32
    NEXT

Lprop_put_array_el:
    ldp x1, x2, [JS_ASM_REG_SP, #-48]
    ldp x3, x4, [JS_ASM_REG_SP, #-32]
    cmn x2, #1
    b.ne Lprop_put_array_el_slow
    cbnz x4, Lprop_put_array_el_slow
    mov x9, x1
    ldrh w10, [x9, #JS_ASM_OBJECT_CLASS]
    cmp w10, #JS_ASM_CLASS_ARRAY
    b.ne Lprop_put_array_el_slow
    ldr w10, [x9, #JS_ASM_ARRAY_COUNT]
    cmp w3, w10
    b.lo Lprop_put_array_el_existing
    b.ne Lprop_put_array_el_slow
Lprop_put_array_el_append:
    // Original in-capacity append guard, including prototype and length rules.
    ldrb w11, [x9, #JS_ASM_OBJECT_FLAGS]
    tbz w11, #4, Lprop_put_array_el_slow
    tbz w11, #1, Lprop_put_array_el_slow
    ldr x12, [x9, #JS_ASM_OBJECT_SHAPE]
    ldr x13, [x12, #JS_ASM_SHAPE_PROTO]
    cbz x13, Lprop_put_array_el_extend
    ldrb w13, [x13, #JS_ASM_OBJECT_FLAGS]
    tbz w13, #0, Lprop_put_array_el_slow
Lprop_put_array_el_extend:
    ldr x14, [x9, #JS_ASM_OBJECT_PROP]
    ldr x11, [x14, #8]
    cbnz x11, Lprop_put_array_el_slow
    add w15, w3, #1
    ldr w16, [x9, #JS_ASM_ARRAY_CAPACITY]
    cmp w15, w16
    b.hi Lprop_put_array_el_slow
    ldr w17, [x14]
    cmp w15, w17
    b.ls Lprop_put_array_el_extend_store
    ldr w16, [x12, #JS_ASM_SHAPE_HASH_MASK]
    add w16, w16, #1
    add x12, x12, #JS_ASM_SHAPE_SIZE
    add x12, x12, x16, lsl #2
    ldr w16, [x12]
    tbz w16, #27, Lprop_put_array_el_slow
    stp x15, xzr, [x14]
Lprop_put_array_el_extend_store:
    str w15, [x9, #JS_ASM_ARRAY_COUNT]
    ldr x10, [x9, #JS_ASM_ARRAY_VALUES]
    add x10, x10, w3, uxtw #4
    ldp x5, x6, [JS_ASM_REG_SP, #-16]
    stp x5, x6, [x10]
    b Lprop_put_array_el_release
Lprop_put_array_el_existing:
    ldr x10, [x9, #JS_ASM_ARRAY_VALUES]
    add x10, x10, w3, uxtw #4
    ldp x1, x2, [x10]
    ldp x5, x6, [JS_ASM_REG_SP, #-16]
    stp x5, x6, [x10]
    RELEASE_VALUE
Lprop_put_array_el_release:
    PROPS_FREE -48
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #48
    NEXT
Lprop_put_array_el_slow:
    ldp x1, x2, [JS_ASM_REG_SP, #-48]
    ldp x3, x4, [JS_ASM_REG_SP, #-32]
    ldp x5, x6, [JS_ASM_REG_SP, #-16]
Lprop_put_array_el_call:
    PROPS_CALL js_asm_rt_set_key
    str w0, [sp, #-16]!
    PROPS_FREE -48
    ldr w0, [sp], #16
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #48
    tbnz w0, #31, Lexception
    NEXT


Lprop_put_ref_value:
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    PROPS_CALL js_asm_rt_atom
    cbz w0, Lexception
    str w0, [sp, #-16]!
    ldur x9, [JS_ASM_REG_SP, #-40]
    cmp x9, #3
    b.ne Lprop_put_ref_has
    PROPS_CALL js_asm_rt_strict
    cbnz w0, Lprop_put_ref_undefined
    PROPS_CALL js_asm_rt_global
    PROPS_DUP x0, x1
    stp x0, x1, [JS_ASM_REG_SP, #-48]
Lprop_put_ref_has:
    ldr w3, [sp]
    ldp x1, x2, [JS_ASM_REG_SP, #-48]
    PROPS_CALL js_asm_rt_has
    tbnz w0, #31, Lprop_put_ref_error
    cbnz w0, Lprop_put_ref_set
    PROPS_CALL js_asm_rt_strict
    cbnz w0, Lprop_put_ref_undefined
Lprop_put_ref_set:
    ldr w3, [sp]
    ldp x1, x2, [JS_ASM_REG_SP, #-48]
    ldp x4, x5, [JS_ASM_REG_SP, #-16]
    mov x6, x1
    mov x7, x2
    PROPS_CALL js_asm_rt_set
    str w0, [sp, #8]
    ldr w1, [sp]
    PROPS_CALL js_asm_rt_free_atom
    PROPS_FREE -32
    PROPS_FREE -48
    ldr w0, [sp, #8]
    add sp, sp, #16
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #48
    tbnz w0, #31, Lexception
    NEXT
Lprop_put_ref_undefined:
    ldr w1, [sp]
    PROPS_CALL js_asm_rt_undefined_ref
Lprop_put_ref_error:
    ldr w1, [sp]
    PROPS_CALL js_asm_rt_free_atom
    add sp, sp, #16
    b Lexception

Lprop_put_super_value:
    ldur x9, [JS_ASM_REG_SP, #-40]
    cmn x9, #1
    b.ne Lprop_put_super_bad
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    PROPS_CALL js_asm_rt_atom
    cbz w0, Lexception
    str w0, [sp, #-16]!
    mov w3, w0
    ldp x1, x2, [JS_ASM_REG_SP, #-48]
    ldp x4, x5, [JS_ASM_REG_SP, #-16]
    ldp x6, x7, [JS_ASM_REG_SP, #-64]
    PROPS_CALL js_asm_rt_set
    str w0, [sp, #8]
    ldr w1, [sp]
    PROPS_CALL js_asm_rt_free_atom
    PROPS_FREE -64
    PROPS_FREE -48
    PROPS_FREE -32
    ldr w0, [sp, #8]
    add sp, sp, #16
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #64
    tbnz w0, #31, Lexception
    NEXT
Lprop_put_super_bad:
    PROPS_CALL js_asm_rt_bad_object
    b Lexception

Lprop_define_array_el:
    ldp x1, x2, [JS_ASM_REG_SP, #-48]
    ldp x3, x4, [JS_ASM_REG_SP, #-32]
    PROPS_DUP x3, x4
    ldp x5, x6, [JS_ASM_REG_SP, #-16]
    PROPS_CALL js_asm_rt_define_key
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    tbnz w0, #31, Lexception
    NEXT


Lprop_append:
    mov x1, JS_ASM_REG_SP
    PROPS_CALL js_asm_rt_append
    cbnz w0, Lexception
    PROPS_FREE -16
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lprop_copy_data_properties:
    ldrb w9, [JS_ASM_REG_PC], #1
    and x10, x9, #3
    add x10, x10, #1
    sub x10, JS_ASM_REG_SP, x10, lsl #4
    ldp x1, x2, [x10]
    ubfx x10, x9, #2, #3
    add x10, x10, #1
    sub x10, JS_ASM_REG_SP, x10, lsl #4
    ldp x3, x4, [x10]
    ubfx x10, x9, #5, #3
    add x10, x10, #1
    sub x10, JS_ASM_REG_SP, x10, lsl #4
    ldp x5, x6, [x10]
    PROPS_CALL js_asm_rt_copy
    cbnz w0, Lexception
    NEXT

Lprop_in:
    ldur x9, [JS_ASM_REG_SP, #-8]
    cmn x9, #1
    b.ne Lprop_in_bad
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    PROPS_CALL js_asm_rt_atom
    cbz w0, Lexception
    str w0, [sp, #-16]!
    mov w3, w0
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    PROPS_CALL js_asm_rt_has
    str w0, [sp, #8]
    ldr w1, [sp]
    PROPS_CALL js_asm_rt_free_atom
    ldr w0, [sp, #8]
    add sp, sp, #16
    tbnz w0, #31, Lexception
    str w0, [sp, #-16]!
    PROPS_FREE -32
    PROPS_FREE -16
    ldr w0, [sp], #16
    mov x1, #1
    stp x0, x1, [JS_ASM_REG_SP, #-32]
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT
Lprop_in_bad:
    PROPS_CALL js_asm_rt_bad_in
    b Lexception

Lprop_private_in:
    ldur x9, [JS_ASM_REG_SP, #-24]
    cmn x9, #1
    b.ne Lprop_private_in_bad
    ldur x9, [JS_ASM_REG_SP, #-8]
    cmn x9, #1
    b.eq Lprop_private_in_brand
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    PROPS_CALL js_asm_rt_atom
    cbz w0, Lexception
    str w0, [sp, #-16]!
    mov w3, w0
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    PROPS_CALL js_asm_rt_own
    str w0, [sp, #8]
    ldr w1, [sp]
    PROPS_CALL js_asm_rt_free_atom
    ldr w0, [sp, #8]
    add sp, sp, #16
    tbnz w0, #31, Lexception
    str w0, [sp, #-16]!
    PROPS_FREE -32
    PROPS_FREE -16
    ldr w0, [sp], #16
    mov x1, #1
    stp x0, x1, [JS_ASM_REG_SP, #-32]
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT
Lprop_private_in_bad:
    PROPS_CALL js_asm_rt_bad_in
    b Lexception
Lprop_private_in_brand:
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    PROPS_CALL js_asm_rt_brand
    tbnz w0, #31, Lexception
    str w0, [sp, #-16]!
    PROPS_FREE -32
    PROPS_FREE -16
    ldr w0, [sp], #16
    mov x1, #1
    stp x0, x1, [JS_ASM_REG_SP, #-32]
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lprop_instanceof:
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    PROPS_CALL js_asm_rt_instance
    tbnz w0, #31, Lexception
    str w0, [sp, #-16]!
    PROPS_FREE -32
    PROPS_FREE -16
    ldr w0, [sp], #16
    mov x1, #1
    stp x0, x1, [JS_ASM_REG_SP, #-32]
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lprop_delete:
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    PROPS_CALL js_asm_rt_atom
    cbz w0, Lexception
    str w0, [sp, #-16]!
    mov w3, w0
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    PROPS_CALL js_asm_rt_delete
    str w0, [sp, #8]
    ldr w1, [sp]
    PROPS_CALL js_asm_rt_free_atom
    ldr w0, [sp, #8]
    add sp, sp, #16
    tbnz w0, #31, Lexception
    str w0, [sp, #-16]!
    PROPS_FREE -32
    PROPS_FREE -16
    ldr w0, [sp], #16
    mov x1, #1
    stp x0, x1, [JS_ASM_REG_SP, #-32]
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lprop_delete_var:
    ldr w1, [JS_ASM_REG_PC], #4
    PROPS_CALL js_asm_rt_delete_global
    tbnz w0, #31, Lexception
    mov x1, #1
    stp x0, x1, [JS_ASM_REG_SP], #16
    NEXT


Lprop_to_object:
    ldur x9, [JS_ASM_REG_SP, #-8]
    cmn x9, #1
    b.eq Lprop_to_object_done
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    PROPS_CALL js_asm_rt_object
    cmp x1, #6
    b.eq Lexception
    PROPS_KEEP_RESULT_FREE -16
    stp x0, x1, [JS_ASM_REG_SP, #-16]
Lprop_to_object_done:
    NEXT


Lprop_to_propkey:
    ldur x9, [JS_ASM_REG_SP, #-8]
    cbz x9, Lprop_to_propkey_done
    cmn x9, #-JS_ASM_TAG_STRING
    b.eq Lprop_to_propkey_done
    cmn x9, #-JS_ASM_TAG_SYMBOL
    b.eq Lprop_to_propkey_done
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    PROPS_CALL js_asm_rt_key
    cmp x1, #6
    b.eq Lexception
    PROPS_KEEP_RESULT_FREE -16
    stp x0, x1, [JS_ASM_REG_SP, #-16]
Lprop_to_propkey_done:
    NEXT


LLVM_plain_get_field
LLVM_plain_get_field2
LLVM_plain_get_length

.macro NATIVE_ARRAY_GET name, keep=0
Lprop_\name:
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    DENSE_ARRAY_GET Larray_slow\@, Larray_typed\@
    b Larray_result\@
Larray_slow\@:
Lprop_array_slow_\name:
    PROPS_CALL js_asm_rt_get_key
    cmp x1, #6
    b.eq Larray_error\@
Larray_result\@:
    .if \keep
    stp x0, x1, [JS_ASM_REG_SP, #-16]
    .else
    PROPS_KEEP_RESULT_FREE -32
    stp x0, x1, [JS_ASM_REG_SP, #-32]
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    .endif
    NEXT
Larray_typed\@:
    adr x16, Larray_slow\@
    adr x17, Larray_result\@
    b Ltyped_array_get
Larray_error\@:
    .if \keep
    mov x9, #3
    stp xzr, x9, [JS_ASM_REG_SP, #-16]
    .else
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    .endif
    b Lexception
.endm
NATIVE_ARRAY_GET get_array_el
NATIVE_ARRAY_GET get_array_el2, 1

/* Borrowed receiver/key have passed the object + integer guards. Numeric
 * typed-array loads mirror JS_GetPropertyValue; BigInt/Float16 and misses
 * retain that C service. x16/x17 are miss/success continuations. */
Ltyped_array_get:
    sub w9, w9, #JS_ASM_CLASS_UINT8C_ARRAY
    cmp w9, #(JS_ASM_CLASS_FLOAT64_ARRAY - JS_ASM_CLASS_UINT8C_ARRAY)
    b.hi Ltyped_array_miss
    ldr w10, [x1, #JS_ASM_ARRAY_COUNT]
    cmp w3, w10
    b.hs Ltyped_array_miss
    ldr x12, [x1, #JS_ASM_ARRAY_VALUES]
    adr x10, Ltyped_array_table
    ldrsw x11, [x10, w9, uxtw #2]
    add x10, x10, x11
    br x10
Ltyped_array_miss:
    br x16
Ltyped_array_uint8:
    ldrb w0, [x12, w3, uxtw]
    b Ltyped_array_integer
Ltyped_array_int8:
    ldrsb w0, [x12, w3, uxtw]
    b Ltyped_array_integer
Ltyped_array_int16:
    ldrsh w0, [x12, w3, uxtw #1]
    b Ltyped_array_integer
Ltyped_array_uint16:
    ldrh w0, [x12, w3, uxtw #1]
    b Ltyped_array_integer
Ltyped_array_int32:
    ldr w0, [x12, w3, uxtw #2]
Ltyped_array_integer:
    mov x1, #0
    br x17
Ltyped_array_uint32:
    ldr w0, [x12, w3, uxtw #2]
    tbz w0, #31, Ltyped_array_integer
    ucvtf d0, w0
    b Ltyped_array_float
Ltyped_array_float32:
    ldr s0, [x12, w3, uxtw #2]
    fcvt d0, s0
    b Ltyped_array_float
Ltyped_array_float64:
    ldr d0, [x12, w3, uxtw #3]
Ltyped_array_float:
    fmov x0, d0
    mov x1, #8
    br x17
.p2align 2
Ltyped_array_table:
    .word Ltyped_array_uint8 - Ltyped_array_table
    .word Ltyped_array_int8 - Ltyped_array_table
    .word Ltyped_array_uint8 - Ltyped_array_table
    .word Ltyped_array_int16 - Ltyped_array_table
    .word Ltyped_array_uint16 - Ltyped_array_table
    .word Ltyped_array_int32 - Ltyped_array_table
    .word Ltyped_array_uint32 - Ltyped_array_table
    .word Ltyped_array_miss - Ltyped_array_table
    .word Ltyped_array_miss - Ltyped_array_table
    .word Ltyped_array_miss - Ltyped_array_table
    .word Ltyped_array_float32 - Ltyped_array_table
    .word Ltyped_array_float64 - Ltyped_array_table

Lprop_push_atom_value:
    ldr w1, [JS_ASM_REG_PC], #4
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_prop_push_atom_value
    cmp x1, #6
    b.eq Lprop_exception
    stp x0, x1, [JS_ASM_REG_SP], #16
    NEXT


Lprop_private_symbol:
    ldr w1, [JS_ASM_REG_PC], #4
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_prop_private_symbol
    cmp x1, #6
    b.eq Lprop_exception
    stp x0, x1, [JS_ASM_REG_SP], #16
    NEXT


Lprop_object:
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_prop_object
    cmp x1, #6
    b.eq Lprop_exception
    stp x0, x1, [JS_ASM_REG_SP], #16
    NEXT


Lprop_push_empty_string:
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_prop_push_empty_string
    cmp x1, #6
    b.eq Lprop_exception
    stp x0, x1, [JS_ASM_REG_SP], #16
    NEXT

Lprop_exception:
    ldr JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_SP]
    b Lexception

.cfi_def_cfa x29, 128
