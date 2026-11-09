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

Lbind_get_loc_check:
    ldrh w1, [JS_ASM_REG_PC], #2
    add x10, JS_ASM_REG_LOCALS, x1, lsl #4
    ldp x3, x4, [x10]
    cmp x4, #4
    b.ne Lbind_get_loc_check_ok
    ldurh w1, [JS_ASM_REG_PC, #-2]
    mov w2, #0
    BIND_SYNC
    CALL_C js_asm_binding_tdz
    b Lexception
Lbind_get_loc_check_ok:
    BIND_DUP
    stp x3, x4, [JS_ASM_REG_SP], #16
    NEXT

Lbind_get_loc_checkthis:
    ldrh w1, [JS_ASM_REG_PC], #2
    add x10, JS_ASM_REG_LOCALS, x1, lsl #4
    ldp x3, x4, [x10]
    cmp x4, #4
    b.ne Lbind_get_loc_checkthis_ok
    ldurh w1, [JS_ASM_REG_PC, #-2]
    BIND_SYNC
    CALL_C js_asm_binding_tdz_this
    b Lexception
Lbind_get_loc_checkthis_ok:
    BIND_DUP
    stp x3, x4, [JS_ASM_REG_SP], #16
    NEXT

Lbind_put_loc_check:
    ldrh w1, [JS_ASM_REG_PC], #2
    add x10, JS_ASM_REG_LOCALS, x1, lsl #4
    ldp x3, x4, [x10]
    cmp x4, #4
    b.ne Lbind_put_loc_check_ok
    ldurh w1, [JS_ASM_REG_PC, #-2]
    mov w2, #0
    BIND_SYNC
    CALL_C js_asm_binding_tdz
    b Lexception
Lbind_put_loc_check_ok:
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    BIND_FREE
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lbind_set_loc_check:
    ldrh w1, [JS_ASM_REG_PC], #2
    add x10, JS_ASM_REG_LOCALS, x1, lsl #4
    ldp x3, x4, [x10]
    cmp x4, #4
    b.ne Lbind_set_loc_check_ok
    ldurh w1, [JS_ASM_REG_PC, #-2]
    mov w2, #0
    BIND_SYNC
    CALL_C js_asm_binding_tdz
    b Lexception
Lbind_set_loc_check_ok:
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    BIND_DUP
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    BIND_FREE
    NEXT

Lbind_put_loc_check_init:
    ldrh w1, [JS_ASM_REG_PC], #2
    add x10, JS_ASM_REG_LOCALS, x1, lsl #4
    ldp x3, x4, [x10]
    cmp x4, #4
    b.eq Lbind_put_loc_check_init_ok
    ldurh w1, [JS_ASM_REG_PC, #-2]
    BIND_SYNC
    CALL_C js_asm_binding_init_error
    b Lexception
Lbind_put_loc_check_init_ok:
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    BIND_FREE
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lbind_get_var_ref_check:
    ldrh w1, [JS_ASM_REG_PC], #2
    LOAD_VAR_REF_SLOT
    ldp x3, x4, [x10]
    cmp x4, #4
    b.ne Lbind_get_var_ref_check_ok
    ldurh w1, [JS_ASM_REG_PC, #-2]
    mov w2, #1
    BIND_SYNC
    CALL_C js_asm_binding_tdz
    b Lexception
Lbind_get_var_ref_check_ok:
    BIND_DUP
    stp x3, x4, [JS_ASM_REG_SP], #16
    NEXT

Lbind_put_var_ref_check:
    ldrh w1, [JS_ASM_REG_PC], #2
    LOAD_VAR_REF_SLOT
    ldp x3, x4, [x10]
    cmp x4, #4
    b.ne Lbind_put_var_ref_check_ok
    ldurh w1, [JS_ASM_REG_PC, #-2]
    mov w2, #1
    BIND_SYNC
    CALL_C js_asm_binding_tdz
    b Lexception
Lbind_put_var_ref_check_ok:
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    BIND_FREE
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lbind_put_var_ref_check_init:
    ldrh w1, [JS_ASM_REG_PC], #2
    LOAD_VAR_REF_SLOT
    ldp x3, x4, [x10]
    cmp x4, #4
    b.eq Lbind_put_var_ref_check_init_ok
    ldurh w1, [JS_ASM_REG_PC, #-2]
    mov w2, #1
    BIND_SYNC
    CALL_C js_asm_binding_tdz
    b Lexception
Lbind_put_var_ref_check_init_ok:
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    BIND_FREE
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lbind_get_var_undef:
    ldrh w1, [JS_ASM_REG_PC], #2
    LOAD_VAR_REF_SLOT
    ldp x3, x4, [x10]
    cmp x4, #4
    b.eq Lbind_get_var_undef_uninit
    BIND_DUP
    b Lbind_get_var_undef_push
Lbind_get_var_undef_uninit:
    // Metadata is needed only for an uninitialized cell.
    ldurh w1, [JS_ASM_REG_PC, #-2]
    BIND_SYNC
    CALL_C js_asm_binding_info
    tbz x1, #2, Lbind_get_var_undef_global
    ldurh w1, [JS_ASM_REG_PC, #-2]
    BIND_SYNC
    CALL_C js_asm_binding_uninitialized
    b Lexception
Lbind_get_var_undef_global:
    ldurh w1, [JS_ASM_REG_PC, #-2]
    mov w2, #0
    BIND_SYNC
    CALL_C js_asm_binding_global_get
    mov x3, x0
    mov x4, x1
    cmp x4, #6
    b.eq Lexception
Lbind_get_var_undef_push:
    stp x3, x4, [JS_ASM_REG_SP], #16
    NEXT

Lbind_get_var:
    ldrh w1, [JS_ASM_REG_PC], #2
    LOAD_VAR_REF_SLOT
    ldp x3, x4, [x10]
    cmp x4, #4
    b.eq Lbind_get_var_uninit
    BIND_DUP
    b Lbind_get_var_push
Lbind_get_var_uninit:
    // Metadata is needed only for an uninitialized cell.
    ldurh w1, [JS_ASM_REG_PC, #-2]
    BIND_SYNC
    CALL_C js_asm_binding_info
    tbz x1, #2, Lbind_get_var_global
    ldurh w1, [JS_ASM_REG_PC, #-2]
    BIND_SYNC
    CALL_C js_asm_binding_uninitialized
    b Lexception
Lbind_get_var_global:
    ldurh w1, [JS_ASM_REG_PC, #-2]
    mov w2, #1
    BIND_SYNC
    CALL_C js_asm_binding_global_get
    mov x3, x0
    mov x4, x1
    cmp x4, #6
    b.eq Lexception
Lbind_get_var_push:
    stp x3, x4, [JS_ASM_REG_SP], #16
    NEXT

Lbind_put_var:
    ldrh w1, [JS_ASM_REG_PC], #2
    BIND_SYNC
    CALL_C js_asm_binding_info
    mov x10, x0
    ldr x9, [x10, #8]
    cmp x9, #4
    b.eq Lbind_put_var_special
    tbz x1, #0, Lbind_put_var_store
Lbind_put_var_special:
    tbz x1, #1, Lbind_put_var_global
    cmp x9, #4
    b.ne Lbind_put_var_readonly
    ldurh w1, [JS_ASM_REG_PC, #-2]
    BIND_SYNC
    CALL_C js_asm_binding_uninitialized
    b Lexception
Lbind_put_var_readonly:
    ldurh w1, [JS_ASM_REG_PC, #-2]
    BIND_SYNC
    CALL_C js_asm_binding_readonly
    b Lexception
Lbind_put_var_global:
    ldurh w1, [JS_ASM_REG_PC, #-2]
    BIND_SYNC
    CALL_C js_asm_binding_global_has
    tbnz w0, #31, Lexception
    cbnz w0, Lbind_put_var_setglobal
    BIND_SYNC
    CALL_C js_asm_binding_strict
    cbz w0, Lbind_put_var_setglobal
    ldurh w1, [JS_ASM_REG_PC, #-2]
    BIND_SYNC
    CALL_C js_asm_binding_undefined
    b Lexception
Lbind_put_var_setglobal:
    ldurh w1, [JS_ASM_REG_PC, #-2]
    ldp x2, x3, [JS_ASM_REG_SP, #-16]
    BIND_SYNC
    CALL_C js_asm_binding_global_set
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    str JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_SP]
    tbnz w0, #31, Lexception
    b Lbind_put_var_done
Lbind_put_var_store:
    ldp x1, x2, [x10]
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    stp x3, x4, [x10]
    BIND_FREE
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
Lbind_put_var_done:
    NEXT

Lbind_put_var_init:
    ldrh w1, [JS_ASM_REG_PC], #2
    BIND_SYNC
    CALL_C js_asm_binding_info
    mov x10, x0
    ldr x9, [x10, #8]
    cmp x9, #4
    b.eq Lbind_put_var_init_special
    tbz x1, #0, Lbind_put_var_init_store
Lbind_put_var_init_special:
    tbz x1, #1, Lbind_put_var_init_global
    b Lbind_put_var_init_store
Lbind_put_var_init_global:
    ldurh w1, [JS_ASM_REG_PC, #-2]
    BIND_SYNC
    CALL_C js_asm_binding_global_has
    tbnz w0, #31, Lexception
    cbnz w0, Lbind_put_var_init_setglobal
    BIND_SYNC
    CALL_C js_asm_binding_strict
    cbz w0, Lbind_put_var_init_setglobal
    ldurh w1, [JS_ASM_REG_PC, #-2]
    BIND_SYNC
    CALL_C js_asm_binding_undefined
    b Lexception
Lbind_put_var_init_setglobal:
    ldurh w1, [JS_ASM_REG_PC, #-2]
    ldp x2, x3, [JS_ASM_REG_SP, #-16]
    BIND_SYNC
    CALL_C js_asm_binding_global_set
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    str JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_SP]
    tbnz w0, #31, Lexception
    b Lbind_put_var_init_done
Lbind_put_var_init_store:
    ldp x1, x2, [x10]
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    stp x3, x4, [x10]
    BIND_FREE
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
Lbind_put_var_init_done:
    NEXT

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
