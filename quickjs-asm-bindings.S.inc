HIDDEN js_asm_binding_add_ref_property
HIDDEN js_asm_binding_atom_value
HIDDEN js_asm_binding_capture
HIDDEN js_asm_binding_close
HIDDEN js_asm_binding_close_slot
HIDDEN js_asm_binding_existing_ref
HIDDEN js_asm_binding_free_ref
HIDDEN js_asm_binding_global_get
HIDDEN js_asm_binding_global_has
HIDDEN js_asm_binding_global_ref
HIDDEN js_asm_binding_global_set
HIDDEN js_asm_binding_info
HIDDEN js_asm_binding_init_error
HIDDEN js_asm_binding_null_object
HIDDEN js_asm_binding_readonly
HIDDEN js_asm_binding_strict
HIDDEN js_asm_binding_tdz
HIDDEN js_asm_binding_tdz_this
HIDDEN js_asm_binding_undefined
HIDDEN js_asm_binding_uninitialized
/* Binding handlers: operands, TDZ checks, refcounts and stack movement
 * live in assembly; C services perform binding resolution/object creation. */
.macro BIND_SYNC
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
.endm
.macro BIND_DUP
    tbz x4, #63, Lbind_dup_done\@
    ldur w9, [x3, #-4]
    add w9, w9, #1
    stur w9, [x3, #-4]
Lbind_dup_done\@:
.endm
.macro BIND_FREE
    RELEASE_VALUE
.endm

LLVM_plain_get_loc_check

LLVM_plain_get_loc_checkthis

LLVM_plain_put_loc_check

LLVM_plain_set_loc_check

LLVM_plain_put_loc_check_init

LLVM_plain_get_var_ref_check

LLVM_plain_put_var_ref_check

LLVM_plain_put_var_ref_check_init

LLVM_plain_get_var_undef

LLVM_plain_get_var

LLVM_plain_put_var

LLVM_plain_put_var_init

LLVM_plain_close_loc

LLVM_plain_make_loc_ref

LLVM_plain_make_arg_ref

LLVM_plain_make_var_ref_ref

LLVM_plain_make_var_ref

.purgem BIND_SYNC
.purgem BIND_DUP
.purgem BIND_FREE
