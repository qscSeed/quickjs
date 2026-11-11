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
LLVM_plain_put_field

LLVM_plain_get_private_field

LLVM_plain_put_private_field

LLVM_plain_define_private_field

LLVM_plain_define_field

LLVM_plain_set_name

LLVM_plain_set_name_computed

LLVM_plain_set_proto

LLVM_plain_set_home_object

LLVM_plain_define_method

LLVM_plain_define_method_computed

LLVM_plain_define_class

LLVM_plain_define_class_computed

LLVM_plain_get_array_el3

LLVM_plain_get_ref_value

LLVM_plain_get_super_value

LLVM_plain_put_array_el

LLVM_plain_put_ref_value

LLVM_plain_put_super_value

LLVM_plain_define_array_el

LLVM_plain_append

LLVM_plain_copy_data_properties

LLVM_plain_in

LLVM_plain_private_in

LLVM_plain_instanceof

LLVM_plain_delete

LLVM_plain_delete_var

LLVM_plain_to_object

LLVM_plain_to_propkey

LLVM_plain_get_field
LLVM_plain_get_field2
LLVM_plain_get_length

LLVM_plain_get_array_el
LLVM_plain_get_array_el2

LLVM_plain_push_atom_value

LLVM_plain_private_symbol

LLVM_plain_object

LLVM_plain_push_empty_string

.cfi_def_cfa x29, 128
