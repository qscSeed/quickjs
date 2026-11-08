/* x29 is the fixed js_asm_run frame base; native temporary pushes do not
 * change CFA. Restore SP-based CFA for the following included handlers. */
.cfi_def_cfa x29, 128
HIDDEN js_asm_free_value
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
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x19
    CALL_C \target
.endm
.macro PROPS_FREE offset
    ldp x1, x2, [x21, #\offset]
    PROPS_CALL js_asm_free_value
.endm
.macro PROPS_DUP payload, tag
    tbz \tag, #63, Lprop_dup_done\@
    ldur w9, [\payload, #-4]
    add w9, w9, #1
    stur w9, [\payload, #-4]
Lprop_dup_done\@:
.endm
Lprop_put_field:
    ldr w3, [x20], #4
    ldp x1, x2, [x21, #-32]
    ldp x4, x5, [x21, #-16]
    mov x6, x1
    mov x7, x2
    PROPS_CALL js_asm_rt_set
    str w0, [sp, #-16]!
    PROPS_FREE -32
    ldr w0, [sp], #16
    sub x21, x21, #32
    tbnz w0, #31, Lexception
    NEXT


Lprop_get_private_field:
    ldp x1, x2, [x21, #-32]
    ldp x3, x4, [x21, #-16]
    PROPS_CALL js_asm_rt_get_private
    stp x0, x1, [sp, #-16]!
    PROPS_FREE -16
    PROPS_FREE -32
    ldp x0, x1, [sp], #16
    stp x0, x1, [x21, #-32]
    sub x21, x21, #16
    cmp x1, #6
    b.eq Lexception
    NEXT


Lprop_put_private_field:
    ldp x1, x2, [x21, #-48]
    ldp x3, x4, [x21, #-16]
    ldp x5, x6, [x21, #-32]
    PROPS_CALL js_asm_rt_set_private
    str w0, [sp, #-16]!
    PROPS_FREE -48
    PROPS_FREE -16
    ldr w0, [sp], #16
    sub x21, x21, #48
    tbnz w0, #31, Lexception
    NEXT


Lprop_define_private_field:
    ldp x1, x2, [x21, #-48]
    ldp x3, x4, [x21, #-32]
    ldp x5, x6, [x21, #-16]
    PROPS_CALL js_asm_rt_define_private
    str w0, [sp, #-16]!
    PROPS_FREE -32
    ldr w0, [sp], #16
    sub x21, x21, #32
    tbnz w0, #31, Lexception
    NEXT


Lprop_define_field:
    ldr w3, [x20], #4
    ldp x1, x2, [x21, #-32]
    ldp x4, x5, [x21, #-16]
    PROPS_CALL js_asm_rt_define
    sub x21, x21, #16
    tbnz w0, #31, Lexception
    NEXT


Lprop_set_name:
    ldr w3, [x20], #4
    ldp x1, x2, [x21, #-16]
    PROPS_CALL js_asm_rt_name
    tbnz w0, #31, Lexception
    NEXT


Lprop_set_name_computed:
    ldp x1, x2, [x21, #-16]
    ldp x3, x4, [x21, #-32]
    PROPS_CALL js_asm_rt_name_key
    tbnz w0, #31, Lexception
    NEXT


Lprop_set_proto:
    ldp x3, x4, [x21, #-16]
    cmn x4, #1
    b.eq Lprop_set_proto_apply
    cmp x4, #2
    b.ne Lprop_set_proto_drop
Lprop_set_proto_apply:
    ldp x1, x2, [x21, #-32]
    PROPS_CALL js_asm_rt_prototype
    tbnz w0, #31, Lexception
Lprop_set_proto_drop:
    PROPS_FREE -16
    sub x21, x21, #16
    NEXT


Lprop_set_home_object:
    ldp x1, x2, [x21, #-16]
    ldp x3, x4, [x21, #-32]
    PROPS_CALL js_asm_rt_home
    NEXT


Lprop_define_method:
    ldr w9, [x20], #4
    ldrb w10, [x20], #1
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
    ldp x1, x2, [x21, #-16]
    ldp x5, x6, [x21, #-32]
    PROPS_CALL js_asm_rt_method_properties
    tbnz w0, #31, Lprop_method_literal_cleanup
    ldr w3, [sp]
    ldr w6, [sp, #4]
    ldp x1, x2, [x21, #-32]
    ldp x4, x5, [x21, #-16]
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
    sub x21, x21, #16
    tbnz w0, #31, Lexception
    NEXT

Lprop_define_method_computed:
    ldp x1, x2, [x21, #-32]
    PROPS_CALL js_asm_rt_atom
    cbz w0, Lexception
    mov w9, w0
    ldrb w10, [x20], #1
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
    ldp x1, x2, [x21, #-16]
    ldp x5, x6, [x21, #-48]
    PROPS_CALL js_asm_rt_method_properties
    tbnz w0, #31, Lprop_method_computed_cleanup
    ldr w3, [sp]
    ldr w6, [sp, #4]
    ldp x1, x2, [x21, #-48]
    ldp x4, x5, [x21, #-16]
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
    sub x21, x21, #32
    tbnz w0, #31, Lexception
    NEXT

Lprop_define_class:
    ldr w2, [x20], #4
    ldrb w3, [x20], #1
    mov w4, #0
    mov x1, x21
    PROPS_CALL js_asm_rt_class
    tbnz w0, #31, Lexception
    NEXT

Lprop_define_class_computed:
    ldr w2, [x20], #4
    ldrb w3, [x20], #1
    mov w4, #1
    mov x1, x21
    PROPS_CALL js_asm_rt_class
    tbnz w0, #31, Lexception
    NEXT

Lprop_get_array_el3:
    ldur x9, [x21, #-8]
    cbz x9, Lprop_get_array_el3_read
    cmn x9, #-JS_ASM_TAG_STRING
    b.eq Lprop_get_array_el3_read
    cmn x9, #-JS_ASM_TAG_SYMBOL
    b.eq Lprop_get_array_el3_read
    ldur x9, [x21, #-24]
    cmp x9, #2
    b.eq Lprop_get_array_el3_null
    cmp x9, #3
    b.eq Lprop_get_array_el3_null
    ldp x1, x2, [x21, #-16]
    PROPS_CALL js_asm_rt_key
    cmp x1, #6
    b.eq Lexception
    stp x0, x1, [sp, #-16]!
    PROPS_FREE -16
    ldp x0, x1, [sp], #16
    stp x0, x1, [x21, #-16]
Lprop_get_array_el3_read:
    ldp x1, x2, [x21, #-32]
    ldp x3, x4, [x21, #-16]
    PROPS_DUP x3, x4
    PROPS_CALL js_asm_rt_get_key
    cmp x1, #6
    b.eq Lexception
    stp x0, x1, [x21], #16
    NEXT
Lprop_get_array_el3_null:
    PROPS_CALL js_asm_rt_null_property
    b Lexception


Lprop_get_ref_value:
    ldp x1, x2, [x21, #-16]
    PROPS_CALL js_asm_rt_atom
    cbz w0, Lexception
    str w0, [sp, #-32]!
    ldur x9, [x21, #-24]
    cmp x9, #3
    b.eq Lprop_get_ref_undefined
    mov w3, w0
    ldp x1, x2, [x21, #-32]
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
    ldp x1, x2, [x21, #-32]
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
    stp x0, x1, [x21], #16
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
    ldp x1, x2, [x21, #-16]
    PROPS_CALL js_asm_rt_atom
    cbz w0, Lexception
    str w0, [sp, #-32]!
    mov w3, w0
    ldp x1, x2, [x21, #-32]
    ldp x4, x5, [x21, #-48]
    PROPS_CALL js_asm_rt_get
    stp x0, x1, [sp, #16]
    ldr w1, [sp]
    PROPS_CALL js_asm_rt_free_atom
    ldp x0, x1, [sp, #16]
    add sp, sp, #32
    cmp x1, #6
    b.eq Lexception
    stp x0, x1, [sp, #-16]!
    PROPS_FREE -16
    PROPS_FREE -32
    PROPS_FREE -48
    ldp x0, x1, [sp], #16
    stp x0, x1, [x21, #-48]
    sub x21, x21, #32
    NEXT

Lprop_put_array_el:
    ldp x1, x2, [x21, #-48]
    ldp x3, x4, [x21, #-32]
    ldp x5, x6, [x21, #-16]
    PROPS_CALL js_asm_rt_set_key
    str w0, [sp, #-16]!
    PROPS_FREE -48
    ldr w0, [sp], #16
    sub x21, x21, #48
    tbnz w0, #31, Lexception
    NEXT


Lprop_put_ref_value:
    ldp x1, x2, [x21, #-32]
    PROPS_CALL js_asm_rt_atom
    cbz w0, Lexception
    str w0, [sp, #-16]!
    ldur x9, [x21, #-40]
    cmp x9, #3
    b.ne Lprop_put_ref_has
    PROPS_CALL js_asm_rt_strict
    cbnz w0, Lprop_put_ref_undefined
    PROPS_CALL js_asm_rt_global
    PROPS_DUP x0, x1
    stp x0, x1, [x21, #-48]
Lprop_put_ref_has:
    ldr w3, [sp]
    ldp x1, x2, [x21, #-48]
    PROPS_CALL js_asm_rt_has
    tbnz w0, #31, Lprop_put_ref_error
    cbnz w0, Lprop_put_ref_set
    PROPS_CALL js_asm_rt_strict
    cbnz w0, Lprop_put_ref_undefined
Lprop_put_ref_set:
    ldr w3, [sp]
    ldp x1, x2, [x21, #-48]
    ldp x4, x5, [x21, #-16]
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
    sub x21, x21, #48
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
    ldur x9, [x21, #-40]
    cmn x9, #1
    b.ne Lprop_put_super_bad
    ldp x1, x2, [x21, #-32]
    PROPS_CALL js_asm_rt_atom
    cbz w0, Lexception
    str w0, [sp, #-16]!
    mov w3, w0
    ldp x1, x2, [x21, #-48]
    ldp x4, x5, [x21, #-16]
    ldp x6, x7, [x21, #-64]
    PROPS_CALL js_asm_rt_set
    str w0, [sp, #8]
    ldr w1, [sp]
    PROPS_CALL js_asm_rt_free_atom
    PROPS_FREE -64
    PROPS_FREE -48
    PROPS_FREE -32
    ldr w0, [sp, #8]
    add sp, sp, #16
    sub x21, x21, #64
    tbnz w0, #31, Lexception
    NEXT
Lprop_put_super_bad:
    PROPS_CALL js_asm_rt_bad_object
    b Lexception

Lprop_define_array_el:
    ldp x1, x2, [x21, #-48]
    ldp x3, x4, [x21, #-32]
    PROPS_DUP x3, x4
    ldp x5, x6, [x21, #-16]
    PROPS_CALL js_asm_rt_define_key
    sub x21, x21, #16
    tbnz w0, #31, Lexception
    NEXT


Lprop_append:
    mov x1, x21
    PROPS_CALL js_asm_rt_append
    cbnz w0, Lexception
    PROPS_FREE -16
    sub x21, x21, #16
    NEXT

Lprop_copy_data_properties:
    ldrb w9, [x20], #1
    and x10, x9, #3
    add x10, x10, #1
    sub x10, x21, x10, lsl #4
    ldp x1, x2, [x10]
    ubfx x10, x9, #2, #3
    add x10, x10, #1
    sub x10, x21, x10, lsl #4
    ldp x3, x4, [x10]
    ubfx x10, x9, #5, #3
    add x10, x10, #1
    sub x10, x21, x10, lsl #4
    ldp x5, x6, [x10]
    PROPS_CALL js_asm_rt_copy
    cbnz w0, Lexception
    NEXT

Lprop_in:
    ldur x9, [x21, #-8]
    cmn x9, #1
    b.ne Lprop_in_bad
    ldp x1, x2, [x21, #-32]
    PROPS_CALL js_asm_rt_atom
    cbz w0, Lexception
    str w0, [sp, #-16]!
    mov w3, w0
    ldp x1, x2, [x21, #-16]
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
    stp x0, x1, [x21, #-32]
    sub x21, x21, #16
    NEXT
Lprop_in_bad:
    PROPS_CALL js_asm_rt_bad_in
    b Lexception

Lprop_private_in:
    ldur x9, [x21, #-24]
    cmn x9, #1
    b.ne Lprop_private_in_bad
    ldur x9, [x21, #-8]
    cmn x9, #1
    b.eq Lprop_private_in_brand
    ldp x1, x2, [x21, #-16]
    PROPS_CALL js_asm_rt_atom
    cbz w0, Lexception
    str w0, [sp, #-16]!
    mov w3, w0
    ldp x1, x2, [x21, #-32]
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
    stp x0, x1, [x21, #-32]
    sub x21, x21, #16
    NEXT
Lprop_private_in_bad:
    PROPS_CALL js_asm_rt_bad_in
    b Lexception
Lprop_private_in_brand:
    ldp x1, x2, [x21, #-32]
    ldp x3, x4, [x21, #-16]
    PROPS_CALL js_asm_rt_brand
    tbnz w0, #31, Lexception
    str w0, [sp, #-16]!
    PROPS_FREE -32
    PROPS_FREE -16
    ldr w0, [sp], #16
    mov x1, #1
    stp x0, x1, [x21, #-32]
    sub x21, x21, #16
    NEXT

Lprop_instanceof:
    ldp x1, x2, [x21, #-32]
    ldp x3, x4, [x21, #-16]
    PROPS_CALL js_asm_rt_instance
    tbnz w0, #31, Lexception
    str w0, [sp, #-16]!
    PROPS_FREE -32
    PROPS_FREE -16
    ldr w0, [sp], #16
    mov x1, #1
    stp x0, x1, [x21, #-32]
    sub x21, x21, #16
    NEXT

Lprop_delete:
    ldp x1, x2, [x21, #-16]
    PROPS_CALL js_asm_rt_atom
    cbz w0, Lexception
    str w0, [sp, #-16]!
    mov w3, w0
    ldp x1, x2, [x21, #-32]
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
    stp x0, x1, [x21, #-32]
    sub x21, x21, #16
    NEXT

Lprop_delete_var:
    ldr w1, [x20], #4
    PROPS_CALL js_asm_rt_delete_global
    tbnz w0, #31, Lexception
    mov x1, #1
    stp x0, x1, [x21], #16
    NEXT


Lprop_to_object:
    ldur x9, [x21, #-8]
    cmn x9, #1
    b.eq Lprop_to_object_done
    ldp x1, x2, [x21, #-16]
    PROPS_CALL js_asm_rt_object
    cmp x1, #6
    b.eq Lexception
    stp x0, x1, [sp, #-16]!
    PROPS_FREE -16
    ldp x0, x1, [sp], #16
    stp x0, x1, [x21, #-16]
Lprop_to_object_done:
    NEXT


Lprop_to_propkey:
    ldur x9, [x21, #-8]
    cbz x9, Lprop_to_propkey_done
    cmn x9, #-JS_ASM_TAG_STRING
    b.eq Lprop_to_propkey_done
    cmn x9, #-JS_ASM_TAG_SYMBOL
    b.eq Lprop_to_propkey_done
    ldp x1, x2, [x21, #-16]
    PROPS_CALL js_asm_rt_key
    cmp x1, #6
    b.eq Lexception
    stp x0, x1, [sp, #-16]!
    PROPS_FREE -16
    ldp x0, x1, [sp], #16
    stp x0, x1, [x21, #-16]
Lprop_to_propkey_done:
    NEXT


Lprop_get_field:
    ldp x1, x2, [x21, #-16]
    ldr w3, [x20], #4
    mov x4, x1
    mov x5, x2
    PROPS_CALL js_asm_rt_get
    cmp x1, #6
    b.eq Lexception
    stp x0, x1, [sp, #-16]!
    PROPS_FREE -16
    ldp x0, x1, [sp], #16
    stp x0, x1, [x21, #-16]
    NEXT


Lprop_get_field2:
    ldp x1, x2, [x21, #-16]
    ldr w3, [x20], #4
    mov x4, x1
    mov x5, x2
    PROPS_CALL js_asm_rt_get
    cmp x1, #6
    b.eq Lexception
    stp x0, x1, [x21], #16
    NEXT


Lprop_get_length:
    ldp x1, x2, [x21, #-16]
    PROPS_CALL js_asm_rt_length
    cmp x1, #6
    b.eq Lexception
    stp x0, x1, [sp, #-16]!
    PROPS_FREE -16
    ldp x0, x1, [sp], #16
    stp x0, x1, [x21, #-16]
    NEXT


Lprop_get_array_el:
    ldp x1, x2, [x21, #-32]
    ldp x3, x4, [x21, #-16]
    PROPS_CALL js_asm_rt_get_key
    cmp x1, #6
    b.eq Lprop_get_array_el_error
    stp x0, x1, [sp, #-16]!
    PROPS_FREE -32
    ldp x0, x1, [sp], #16
    stp x0, x1, [x21, #-32]
    sub x21, x21, #16
    NEXT
Lprop_get_array_el_error:
    sub x21, x21, #16
    b Lexception


Lprop_get_array_el2:
    ldp x1, x2, [x21, #-32]
    ldp x3, x4, [x21, #-16]
    PROPS_CALL js_asm_rt_get_key
    cmp x1, #6
    b.eq Lprop_get_array_el2_error
    stp x0, x1, [x21, #-16]
    NEXT
Lprop_get_array_el2_error:
    mov x9, #3
    stp xzr, x9, [x21, #-16]
    b Lexception


Lprop_push_atom_value:
    ldr w1, [x20], #4
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x19
    CALL_C js_asm_prop_push_atom_value
    cmp x1, #6
    b.eq Lprop_exception
    stp x0, x1, [x21], #16
    NEXT


Lprop_private_symbol:
    ldr w1, [x20], #4
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x19
    CALL_C js_asm_prop_private_symbol
    cmp x1, #6
    b.eq Lprop_exception
    stp x0, x1, [x21], #16
    NEXT


Lprop_object:
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x19
    CALL_C js_asm_prop_object
    cmp x1, #6
    b.eq Lprop_exception
    stp x0, x1, [x21], #16
    NEXT


Lprop_push_empty_string:
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x19
    CALL_C js_asm_prop_push_empty_string
    cmp x1, #6
    b.eq Lprop_exception
    stp x0, x1, [x21], #16
    NEXT

Lprop_exception:
    ldr x21, [x19, #JS_ASM_SP]
    b Lexception

.cfi_def_cfa sp, 128
