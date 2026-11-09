/* Native value movement and ownership handlers. Included inside js_asm_run.
 * Each opcode owns its dispatch tail. JSValue is { payload, tag }.
 * Calls use AAPCS64 (state=x0, JSValue=x1/x2), preserve JS_ASM_REG_STATE-JS_ASM_REG_CONTEXT,
 * and never rely on volatile registers surviving a helper.
 */

/* Duplicate x3/x4, using QuickJS's allocation-header refcount. */
.macro VALUES_DUP
    tbz x4, #63, Lvalues_dup_done\@
    ldur w9, [x3, #-4]
    add w9, w9, #1
    stur w9, [x3, #-4]
Lvalues_dup_done\@:
.endm

/* Release x1/x2; only actual destruction calls C. */
.macro VALUES_FREE
    RELEASE_VALUE
.endm

Lvalues_drop:
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    VALUES_FREE
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lvalues_nip:
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    VALUES_FREE
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    stp x3, x4, [JS_ASM_REG_SP, #-32]
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lvalues_nip1:
    ldp x1, x2, [JS_ASM_REG_SP, #-48]
    VALUES_FREE
    ldp x3, x4, [JS_ASM_REG_SP, #-32]
    stp x3, x4, [JS_ASM_REG_SP, #-48]
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    stp x3, x4, [JS_ASM_REG_SP, #-32]
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lvalues_dup2:
    ldp x3, x4, [JS_ASM_REG_SP, #-32]
    VALUES_DUP
    stp x3, x4, [JS_ASM_REG_SP, #0]
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    VALUES_DUP
    stp x3, x4, [JS_ASM_REG_SP, #16]
    add JS_ASM_REG_SP, JS_ASM_REG_SP, #32
    NEXT

Lvalues_dup3:
    ldp x3, x4, [JS_ASM_REG_SP, #-48]
    VALUES_DUP
    stp x3, x4, [JS_ASM_REG_SP, #0]
    ldp x3, x4, [JS_ASM_REG_SP, #-32]
    VALUES_DUP
    stp x3, x4, [JS_ASM_REG_SP, #16]
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    VALUES_DUP
    stp x3, x4, [JS_ASM_REG_SP, #32]
    add JS_ASM_REG_SP, JS_ASM_REG_SP, #48
    NEXT

Lvalues_dup1:
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    stp x3, x4, [JS_ASM_REG_SP]
    ldp x3, x4, [JS_ASM_REG_SP, #-32]
    VALUES_DUP
    stp x3, x4, [JS_ASM_REG_SP, #-16]
    add JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lvalues_insert2:
    ldp x5, x6, [JS_ASM_REG_SP, #-16]
    stp x5, x6, [JS_ASM_REG_SP]
    ldp x3, x4, [JS_ASM_REG_SP, #-32]
    stp x3, x4, [JS_ASM_REG_SP, #-16]
    mov x3, x5
    mov x4, x6
    VALUES_DUP
    stp x3, x4, [JS_ASM_REG_SP, #-32]
    add JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lvalues_insert3:
    ldp x5, x6, [JS_ASM_REG_SP, #-16]
    stp x5, x6, [JS_ASM_REG_SP]
    ldp x3, x4, [JS_ASM_REG_SP, #-32]
    stp x3, x4, [JS_ASM_REG_SP, #-16]
    ldp x3, x4, [JS_ASM_REG_SP, #-48]
    stp x3, x4, [JS_ASM_REG_SP, #-32]
    mov x3, x5
    mov x4, x6
    VALUES_DUP
    stp x3, x4, [JS_ASM_REG_SP, #-48]
    add JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lvalues_insert4:
    ldp x5, x6, [JS_ASM_REG_SP, #-16]
    stp x5, x6, [JS_ASM_REG_SP]
    ldp x3, x4, [JS_ASM_REG_SP, #-32]
    stp x3, x4, [JS_ASM_REG_SP, #-16]
    ldp x3, x4, [JS_ASM_REG_SP, #-48]
    stp x3, x4, [JS_ASM_REG_SP, #-32]
    ldp x3, x4, [JS_ASM_REG_SP, #-64]
    stp x3, x4, [JS_ASM_REG_SP, #-48]
    mov x3, x5
    mov x4, x6
    VALUES_DUP
    stp x3, x4, [JS_ASM_REG_SP, #-64]
    add JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lvalues_perm4:
    ldp x5, x6, [JS_ASM_REG_SP, #-32]
    ldp x3, x4, [JS_ASM_REG_SP, #-48]
    stp x3, x4, [JS_ASM_REG_SP, #-32]
    ldp x3, x4, [JS_ASM_REG_SP, #-64]
    stp x3, x4, [JS_ASM_REG_SP, #-48]
    stp x5, x6, [JS_ASM_REG_SP, #-64]
    NEXT

Lvalues_rot4l:
    ldp x5, x6, [JS_ASM_REG_SP, #-64]
    ldp x3, x4, [JS_ASM_REG_SP, #-48]
    stp x3, x4, [JS_ASM_REG_SP, #-64]
    ldp x3, x4, [JS_ASM_REG_SP, #-32]
    stp x3, x4, [JS_ASM_REG_SP, #-48]
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    stp x3, x4, [JS_ASM_REG_SP, #-32]
    stp x5, x6, [JS_ASM_REG_SP, #-16]
    NEXT

Lvalues_perm5:
    ldp x5, x6, [JS_ASM_REG_SP, #-32]
    ldp x3, x4, [JS_ASM_REG_SP, #-48]
    stp x3, x4, [JS_ASM_REG_SP, #-32]
    ldp x3, x4, [JS_ASM_REG_SP, #-64]
    stp x3, x4, [JS_ASM_REG_SP, #-48]
    ldp x3, x4, [JS_ASM_REG_SP, #-80]
    stp x3, x4, [JS_ASM_REG_SP, #-64]
    stp x5, x6, [JS_ASM_REG_SP, #-80]
    NEXT

Lvalues_rot5l:
    ldp x5, x6, [JS_ASM_REG_SP, #-80]
    ldp x3, x4, [JS_ASM_REG_SP, #-64]
    stp x3, x4, [JS_ASM_REG_SP, #-80]
    ldp x3, x4, [JS_ASM_REG_SP, #-48]
    stp x3, x4, [JS_ASM_REG_SP, #-64]
    ldp x3, x4, [JS_ASM_REG_SP, #-32]
    stp x3, x4, [JS_ASM_REG_SP, #-48]
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    stp x3, x4, [JS_ASM_REG_SP, #-32]
    stp x5, x6, [JS_ASM_REG_SP, #-16]
    NEXT

Lvalues_put_loc:
    ldrh w1, [JS_ASM_REG_PC], #2
    add x10, JS_ASM_REG_LOCALS, x1, lsl #4
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lvalues_put_loc8:
    ldrb w1, [JS_ASM_REG_PC], #1
    add x10, JS_ASM_REG_LOCALS, x1, lsl #4
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lvalues_put_loc0:
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    ldp x1, x2, [JS_ASM_REG_LOCALS, #0]
    stp x3, x4, [JS_ASM_REG_LOCALS, #0]
    VALUES_FREE
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lvalues_put_loc1:
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    ldp x1, x2, [JS_ASM_REG_LOCALS, #16]
    stp x3, x4, [JS_ASM_REG_LOCALS, #16]
    VALUES_FREE
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lvalues_put_loc2:
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    ldp x1, x2, [JS_ASM_REG_LOCALS, #32]
    stp x3, x4, [JS_ASM_REG_LOCALS, #32]
    VALUES_FREE
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lvalues_put_loc3:
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    ldp x1, x2, [JS_ASM_REG_LOCALS, #48]
    stp x3, x4, [JS_ASM_REG_LOCALS, #48]
    VALUES_FREE
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lvalues_set_loc:
    ldrh w1, [JS_ASM_REG_PC], #2
    add x10, JS_ASM_REG_LOCALS, x1, lsl #4
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    VALUES_DUP
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    NEXT

Lvalues_set_loc8:
    ldrb w1, [JS_ASM_REG_PC], #1
    add x10, JS_ASM_REG_LOCALS, x1, lsl #4
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    VALUES_DUP
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    NEXT

Lvalues_set_loc0:
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    VALUES_DUP
    ldp x1, x2, [JS_ASM_REG_LOCALS, #0]
    stp x3, x4, [JS_ASM_REG_LOCALS, #0]
    VALUES_FREE
    NEXT

Lvalues_set_loc1:
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    VALUES_DUP
    ldp x1, x2, [JS_ASM_REG_LOCALS, #16]
    stp x3, x4, [JS_ASM_REG_LOCALS, #16]
    VALUES_FREE
    NEXT

Lvalues_set_loc2:
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    VALUES_DUP
    ldp x1, x2, [JS_ASM_REG_LOCALS, #32]
    stp x3, x4, [JS_ASM_REG_LOCALS, #32]
    VALUES_FREE
    NEXT

Lvalues_set_loc3:
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    VALUES_DUP
    ldp x1, x2, [JS_ASM_REG_LOCALS, #48]
    stp x3, x4, [JS_ASM_REG_LOCALS, #48]
    VALUES_FREE
    NEXT

Lvalues_put_arg:
    ldrh w1, [JS_ASM_REG_PC], #2
    add x10, JS_ASM_REG_ARGS, x1, lsl #4
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lvalues_put_arg0:
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    ldp x1, x2, [JS_ASM_REG_ARGS, #0]
    stp x3, x4, [JS_ASM_REG_ARGS, #0]
    VALUES_FREE
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lvalues_put_arg1:
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    ldp x1, x2, [JS_ASM_REG_ARGS, #16]
    stp x3, x4, [JS_ASM_REG_ARGS, #16]
    VALUES_FREE
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lvalues_put_arg2:
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    ldp x1, x2, [JS_ASM_REG_ARGS, #32]
    stp x3, x4, [JS_ASM_REG_ARGS, #32]
    VALUES_FREE
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lvalues_put_arg3:
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    ldp x1, x2, [JS_ASM_REG_ARGS, #48]
    stp x3, x4, [JS_ASM_REG_ARGS, #48]
    VALUES_FREE
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lvalues_set_arg:
    ldrh w1, [JS_ASM_REG_PC], #2
    add x10, JS_ASM_REG_ARGS, x1, lsl #4
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    VALUES_DUP
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    NEXT

Lvalues_set_arg0:
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    VALUES_DUP
    ldp x1, x2, [JS_ASM_REG_ARGS, #0]
    stp x3, x4, [JS_ASM_REG_ARGS, #0]
    VALUES_FREE
    NEXT

Lvalues_set_arg1:
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    VALUES_DUP
    ldp x1, x2, [JS_ASM_REG_ARGS, #16]
    stp x3, x4, [JS_ASM_REG_ARGS, #16]
    VALUES_FREE
    NEXT

Lvalues_set_arg2:
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    VALUES_DUP
    ldp x1, x2, [JS_ASM_REG_ARGS, #32]
    stp x3, x4, [JS_ASM_REG_ARGS, #32]
    VALUES_FREE
    NEXT

Lvalues_set_arg3:
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    VALUES_DUP
    ldp x1, x2, [JS_ASM_REG_ARGS, #48]
    stp x3, x4, [JS_ASM_REG_ARGS, #48]
    VALUES_FREE
    NEXT

Lvalues_get_var_ref:
    ldrh w1, [JS_ASM_REG_PC], #2
    LOAD_VAR_REF_SLOT
    ldp x3, x4, [x10]
    VALUES_DUP
    stp x3, x4, [JS_ASM_REG_SP], #16
    NEXT

Lvalues_get_var_ref0:
    LOAD_VAR_REF_SLOT 0
    ldp x3, x4, [x10]
    VALUES_DUP
    stp x3, x4, [JS_ASM_REG_SP], #16
    NEXT

Lvalues_get_var_ref1:
    LOAD_VAR_REF_SLOT 1
    ldp x3, x4, [x10]
    VALUES_DUP
    stp x3, x4, [JS_ASM_REG_SP], #16
    NEXT

Lvalues_get_var_ref2:
    LOAD_VAR_REF_SLOT 2
    ldp x3, x4, [x10]
    VALUES_DUP
    stp x3, x4, [JS_ASM_REG_SP], #16
    NEXT

Lvalues_get_var_ref3:
    LOAD_VAR_REF_SLOT 3
    ldp x3, x4, [x10]
    VALUES_DUP
    stp x3, x4, [JS_ASM_REG_SP], #16
    NEXT

Lvalues_put_var_ref:
    ldrh w1, [JS_ASM_REG_PC], #2
    LOAD_VAR_REF_SLOT
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lvalues_put_var_ref0:
    LOAD_VAR_REF_SLOT 0
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lvalues_put_var_ref1:
    LOAD_VAR_REF_SLOT 1
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lvalues_put_var_ref2:
    LOAD_VAR_REF_SLOT 2
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lvalues_put_var_ref3:
    LOAD_VAR_REF_SLOT 3
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Lvalues_set_var_ref:
    ldrh w1, [JS_ASM_REG_PC], #2
    LOAD_VAR_REF_SLOT
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    VALUES_DUP
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    NEXT

Lvalues_set_var_ref0:
    LOAD_VAR_REF_SLOT 0
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    VALUES_DUP
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    NEXT

Lvalues_set_var_ref1:
    LOAD_VAR_REF_SLOT 1
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    VALUES_DUP
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    NEXT

Lvalues_set_var_ref2:
    LOAD_VAR_REF_SLOT 2
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    VALUES_DUP
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    NEXT

Lvalues_set_var_ref3:
    LOAD_VAR_REF_SLOT 3
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    VALUES_DUP
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    NEXT

Lvalues_set_loc_uninitialized:
    ldrh w1, [JS_ASM_REG_PC], #2
    add x10, JS_ASM_REG_LOCALS, x1, lsl #4
    ldp x1, x2, [x10]
    mov x3, #0
    mov x4, #4
    stp x3, x4, [x10]
    VALUES_FREE
    NEXT

.purgem VALUES_DUP
.purgem VALUES_FREE
