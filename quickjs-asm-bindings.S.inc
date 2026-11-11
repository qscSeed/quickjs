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

Lbind_close_loc:
    ldrh w1, [JS_ASM_REG_PC], #2
    BIND_SYNC
    CALL_C js_asm_binding_close_slot
    ldr x1, [x0]
    cbz x1, Lbind_close_loc_done
    str x0, [sp, #-16]!
    BIND_SYNC
    CALL_C js_asm_binding_close
    ldr x10, [sp], #16
    str xzr, [x10]
Lbind_close_loc_done:
    NEXT

Lbind_make_loc_ref:
    add JS_ASM_REG_PC, JS_ASM_REG_PC, #6
    BIND_SYNC
    CALL_C js_asm_binding_null_object
    stp x0, x1, [JS_ASM_REG_SP], #16
    str JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_SP]
    cmp x1, #6
    b.eq Lexception
    ldurh w1, [JS_ASM_REG_PC, #-2]
    BIND_SYNC
    mov w2, #0
    CALL_C js_asm_binding_capture
    cbz x0, Lexception
    str x0, [sp, #-16]!
    ldr x1, [JS_ASM_REG_SP, #-16]
    ldur w2, [JS_ASM_REG_PC, #-6]
    BIND_SYNC
    CALL_C js_asm_binding_add_ref_property
    cbnz x0, Lbind_make_loc_ref_attach
    ldr x1, [sp]
    BIND_SYNC
    CALL_C js_asm_binding_free_ref
    mov x0, #0
    b Lbind_make_loc_ref_cleanup
Lbind_make_loc_ref_attach:
    ldr x9, [sp]
    str x9, [x0]
Lbind_make_loc_ref_cleanup:
    add sp, sp, #16
    cbz x0, Lexception
    ldur w1, [JS_ASM_REG_PC, #-6]
    BIND_SYNC
    CALL_C js_asm_binding_atom_value
    stp x0, x1, [JS_ASM_REG_SP], #16
    NEXT

Lbind_make_arg_ref:
    add JS_ASM_REG_PC, JS_ASM_REG_PC, #6
    BIND_SYNC
    CALL_C js_asm_binding_null_object
    stp x0, x1, [JS_ASM_REG_SP], #16
    str JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_SP]
    cmp x1, #6
    b.eq Lexception
    ldurh w1, [JS_ASM_REG_PC, #-2]
    BIND_SYNC
    mov w2, #1
    CALL_C js_asm_binding_capture
    cbz x0, Lexception
    str x0, [sp, #-16]!
    ldr x1, [JS_ASM_REG_SP, #-16]
    ldur w2, [JS_ASM_REG_PC, #-6]
    BIND_SYNC
    CALL_C js_asm_binding_add_ref_property
    cbnz x0, Lbind_make_arg_ref_attach
    ldr x1, [sp]
    BIND_SYNC
    CALL_C js_asm_binding_free_ref
    mov x0, #0
    b Lbind_make_arg_ref_cleanup
Lbind_make_arg_ref_attach:
    ldr x9, [sp]
    str x9, [x0]
Lbind_make_arg_ref_cleanup:
    add sp, sp, #16
    cbz x0, Lexception
    ldur w1, [JS_ASM_REG_PC, #-6]
    BIND_SYNC
    CALL_C js_asm_binding_atom_value
    stp x0, x1, [JS_ASM_REG_SP], #16
    NEXT

Lbind_make_var_ref_ref:
    add JS_ASM_REG_PC, JS_ASM_REG_PC, #6
    BIND_SYNC
    CALL_C js_asm_binding_null_object
    stp x0, x1, [JS_ASM_REG_SP], #16
    str JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_SP]
    cmp x1, #6
    b.eq Lexception
    ldurh w1, [JS_ASM_REG_PC, #-2]
    BIND_SYNC
    CALL_C js_asm_binding_existing_ref
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
    str x0, [sp, #-16]!
    ldr x1, [JS_ASM_REG_SP, #-16]
    ldur w2, [JS_ASM_REG_PC, #-6]
    BIND_SYNC
    CALL_C js_asm_binding_add_ref_property
    cbnz x0, Lbind_make_var_ref_ref_attach
    ldr x1, [sp]
    BIND_SYNC
    CALL_C js_asm_binding_free_ref
    mov x0, #0
    b Lbind_make_var_ref_ref_cleanup
Lbind_make_var_ref_ref_attach:
    ldr x9, [sp]
    str x9, [x0]
Lbind_make_var_ref_ref_cleanup:
    add sp, sp, #16
    cbz x0, Lexception
    ldur w1, [JS_ASM_REG_PC, #-6]
    BIND_SYNC
    CALL_C js_asm_binding_atom_value
    stp x0, x1, [JS_ASM_REG_SP], #16
    NEXT

Lbind_make_var_ref:
    ldr w1, [JS_ASM_REG_PC], #4
    mov x2, JS_ASM_REG_SP
    BIND_SYNC
    CALL_C js_asm_binding_global_ref
    cbnz w0, Lexception
    add JS_ASM_REG_SP, JS_ASM_REG_SP, #32
    NEXT

.purgem BIND_SYNC
.purgem BIND_DUP
.purgem BIND_FREE
