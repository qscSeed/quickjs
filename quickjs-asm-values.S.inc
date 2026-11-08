/* Native value movement and ownership handlers. Included inside js_asm_run.
 * Each opcode owns its dispatch tail. JSValue is { payload, tag }.
 * Calls use AAPCS64 (state=x0, JSValue=x1/x2), preserve x19-x28,
 * and never rely on volatile registers surviving a helper.
 */
HIDDEN js_asm_free_value
HIDDEN js_asm_get_var_ref_slot

/* Duplicate x3/x4, using QuickJS's allocation-header refcount. */
.macro VALUES_DUP
    tbz x4, #63, Lvalues_dup_done\@
    ldur w9, [x3, #-4]
    add w9, w9, #1
    stur w9, [x3, #-4]
Lvalues_dup_done\@:
.endm

/* Release x1/x2. The helper performs the decrement, including finalizers. */
.macro VALUES_FREE
    tbz x2, #63, Lvalues_free_done\@
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x19
    CALL_C js_asm_free_value
Lvalues_free_done\@:
.endm

Lvalues_drop:
    ldp x1, x2, [x21, #-16]
    VALUES_FREE
    sub x21, x21, #16
    NEXT

Lvalues_nip:
    ldp x1, x2, [x21, #-32]
    VALUES_FREE
    ldp x3, x4, [x21, #-16]
    stp x3, x4, [x21, #-32]
    sub x21, x21, #16
    NEXT

Lvalues_nip1:
    ldp x1, x2, [x21, #-48]
    VALUES_FREE
    ldp x3, x4, [x21, #-32]
    stp x3, x4, [x21, #-48]
    ldp x3, x4, [x21, #-16]
    stp x3, x4, [x21, #-32]
    sub x21, x21, #16
    NEXT

Lvalues_dup2:
    ldp x3, x4, [x21, #-32]
    VALUES_DUP
    stp x3, x4, [x21, #0]
    ldp x3, x4, [x21, #-16]
    VALUES_DUP
    stp x3, x4, [x21, #16]
    add x21, x21, #32
    NEXT

Lvalues_dup3:
    ldp x3, x4, [x21, #-48]
    VALUES_DUP
    stp x3, x4, [x21, #0]
    ldp x3, x4, [x21, #-32]
    VALUES_DUP
    stp x3, x4, [x21, #16]
    ldp x3, x4, [x21, #-16]
    VALUES_DUP
    stp x3, x4, [x21, #32]
    add x21, x21, #48
    NEXT

Lvalues_dup1:
    ldp x3, x4, [x21, #-16]
    stp x3, x4, [x21]
    ldp x3, x4, [x21, #-32]
    VALUES_DUP
    stp x3, x4, [x21, #-16]
    add x21, x21, #16
    NEXT

Lvalues_insert2:
    ldp x5, x6, [x21, #-16]
    stp x5, x6, [x21]
    ldp x3, x4, [x21, #-32]
    stp x3, x4, [x21, #-16]
    mov x3, x5
    mov x4, x6
    VALUES_DUP
    stp x3, x4, [x21, #-32]
    add x21, x21, #16
    NEXT

Lvalues_insert3:
    ldp x5, x6, [x21, #-16]
    stp x5, x6, [x21]
    ldp x3, x4, [x21, #-32]
    stp x3, x4, [x21, #-16]
    ldp x3, x4, [x21, #-48]
    stp x3, x4, [x21, #-32]
    mov x3, x5
    mov x4, x6
    VALUES_DUP
    stp x3, x4, [x21, #-48]
    add x21, x21, #16
    NEXT

Lvalues_insert4:
    ldp x5, x6, [x21, #-16]
    stp x5, x6, [x21]
    ldp x3, x4, [x21, #-32]
    stp x3, x4, [x21, #-16]
    ldp x3, x4, [x21, #-48]
    stp x3, x4, [x21, #-32]
    ldp x3, x4, [x21, #-64]
    stp x3, x4, [x21, #-48]
    mov x3, x5
    mov x4, x6
    VALUES_DUP
    stp x3, x4, [x21, #-64]
    add x21, x21, #16
    NEXT

Lvalues_perm4:
    ldp x5, x6, [x21, #-32]
    ldp x3, x4, [x21, #-48]
    stp x3, x4, [x21, #-32]
    ldp x3, x4, [x21, #-64]
    stp x3, x4, [x21, #-48]
    stp x5, x6, [x21, #-64]
    NEXT

Lvalues_rot4l:
    ldp x5, x6, [x21, #-64]
    ldp x3, x4, [x21, #-48]
    stp x3, x4, [x21, #-64]
    ldp x3, x4, [x21, #-32]
    stp x3, x4, [x21, #-48]
    ldp x3, x4, [x21, #-16]
    stp x3, x4, [x21, #-32]
    stp x5, x6, [x21, #-16]
    NEXT

Lvalues_perm5:
    ldp x5, x6, [x21, #-32]
    ldp x3, x4, [x21, #-48]
    stp x3, x4, [x21, #-32]
    ldp x3, x4, [x21, #-64]
    stp x3, x4, [x21, #-48]
    ldp x3, x4, [x21, #-80]
    stp x3, x4, [x21, #-64]
    stp x5, x6, [x21, #-80]
    NEXT

Lvalues_rot5l:
    ldp x5, x6, [x21, #-80]
    ldp x3, x4, [x21, #-64]
    stp x3, x4, [x21, #-80]
    ldp x3, x4, [x21, #-48]
    stp x3, x4, [x21, #-64]
    ldp x3, x4, [x21, #-32]
    stp x3, x4, [x21, #-48]
    ldp x3, x4, [x21, #-16]
    stp x3, x4, [x21, #-32]
    stp x5, x6, [x21, #-16]
    NEXT

Lvalues_put_loc:
    ldrh w1, [x20], #2
    add x10, x25, x1, lsl #4
    ldp x3, x4, [x21, #-16]
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    sub x21, x21, #16
    NEXT

Lvalues_put_loc8:
    ldrb w1, [x20], #1
    add x10, x25, x1, lsl #4
    ldp x3, x4, [x21, #-16]
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    sub x21, x21, #16
    NEXT

Lvalues_put_loc0:
    mov w1, #0
    add x10, x25, x1, lsl #4
    ldp x3, x4, [x21, #-16]
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    sub x21, x21, #16
    NEXT

Lvalues_put_loc1:
    mov w1, #1
    add x10, x25, x1, lsl #4
    ldp x3, x4, [x21, #-16]
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    sub x21, x21, #16
    NEXT

Lvalues_put_loc2:
    mov w1, #2
    add x10, x25, x1, lsl #4
    ldp x3, x4, [x21, #-16]
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    sub x21, x21, #16
    NEXT

Lvalues_put_loc3:
    mov w1, #3
    add x10, x25, x1, lsl #4
    ldp x3, x4, [x21, #-16]
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    sub x21, x21, #16
    NEXT

Lvalues_set_loc:
    ldrh w1, [x20], #2
    add x10, x25, x1, lsl #4
    ldp x3, x4, [x21, #-16]
    VALUES_DUP
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    NEXT

Lvalues_set_loc8:
    ldrb w1, [x20], #1
    add x10, x25, x1, lsl #4
    ldp x3, x4, [x21, #-16]
    VALUES_DUP
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    NEXT

Lvalues_set_loc0:
    mov w1, #0
    add x10, x25, x1, lsl #4
    ldp x3, x4, [x21, #-16]
    VALUES_DUP
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    NEXT

Lvalues_set_loc1:
    mov w1, #1
    add x10, x25, x1, lsl #4
    ldp x3, x4, [x21, #-16]
    VALUES_DUP
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    NEXT

Lvalues_set_loc2:
    mov w1, #2
    add x10, x25, x1, lsl #4
    ldp x3, x4, [x21, #-16]
    VALUES_DUP
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    NEXT

Lvalues_set_loc3:
    mov w1, #3
    add x10, x25, x1, lsl #4
    ldp x3, x4, [x21, #-16]
    VALUES_DUP
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    NEXT

Lvalues_put_arg:
    ldrh w1, [x20], #2
    add x10, x26, x1, lsl #4
    ldp x3, x4, [x21, #-16]
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    sub x21, x21, #16
    NEXT

Lvalues_put_arg0:
    mov w1, #0
    add x10, x26, x1, lsl #4
    ldp x3, x4, [x21, #-16]
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    sub x21, x21, #16
    NEXT

Lvalues_put_arg1:
    mov w1, #1
    add x10, x26, x1, lsl #4
    ldp x3, x4, [x21, #-16]
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    sub x21, x21, #16
    NEXT

Lvalues_put_arg2:
    mov w1, #2
    add x10, x26, x1, lsl #4
    ldp x3, x4, [x21, #-16]
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    sub x21, x21, #16
    NEXT

Lvalues_put_arg3:
    mov w1, #3
    add x10, x26, x1, lsl #4
    ldp x3, x4, [x21, #-16]
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    sub x21, x21, #16
    NEXT

Lvalues_set_arg:
    ldrh w1, [x20], #2
    add x10, x26, x1, lsl #4
    ldp x3, x4, [x21, #-16]
    VALUES_DUP
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    NEXT

Lvalues_set_arg0:
    mov w1, #0
    add x10, x26, x1, lsl #4
    ldp x3, x4, [x21, #-16]
    VALUES_DUP
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    NEXT

Lvalues_set_arg1:
    mov w1, #1
    add x10, x26, x1, lsl #4
    ldp x3, x4, [x21, #-16]
    VALUES_DUP
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    NEXT

Lvalues_set_arg2:
    mov w1, #2
    add x10, x26, x1, lsl #4
    ldp x3, x4, [x21, #-16]
    VALUES_DUP
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    NEXT

Lvalues_set_arg3:
    mov w1, #3
    add x10, x26, x1, lsl #4
    ldp x3, x4, [x21, #-16]
    VALUES_DUP
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    NEXT

Lvalues_get_var_ref:
    ldrh w1, [x20], #2
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x19
    CALL_C js_asm_get_var_ref_slot
    mov x10, x0
    ldp x3, x4, [x10]
    VALUES_DUP
    stp x3, x4, [x21], #16
    NEXT

Lvalues_get_var_ref0:
    mov w1, #0
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x19
    CALL_C js_asm_get_var_ref_slot
    mov x10, x0
    ldp x3, x4, [x10]
    VALUES_DUP
    stp x3, x4, [x21], #16
    NEXT

Lvalues_get_var_ref1:
    mov w1, #1
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x19
    CALL_C js_asm_get_var_ref_slot
    mov x10, x0
    ldp x3, x4, [x10]
    VALUES_DUP
    stp x3, x4, [x21], #16
    NEXT

Lvalues_get_var_ref2:
    mov w1, #2
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x19
    CALL_C js_asm_get_var_ref_slot
    mov x10, x0
    ldp x3, x4, [x10]
    VALUES_DUP
    stp x3, x4, [x21], #16
    NEXT

Lvalues_get_var_ref3:
    mov w1, #3
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x19
    CALL_C js_asm_get_var_ref_slot
    mov x10, x0
    ldp x3, x4, [x10]
    VALUES_DUP
    stp x3, x4, [x21], #16
    NEXT

Lvalues_put_var_ref:
    ldrh w1, [x20], #2
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x19
    CALL_C js_asm_get_var_ref_slot
    mov x10, x0
    ldp x3, x4, [x21, #-16]
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    sub x21, x21, #16
    NEXT

Lvalues_put_var_ref0:
    mov w1, #0
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x19
    CALL_C js_asm_get_var_ref_slot
    mov x10, x0
    ldp x3, x4, [x21, #-16]
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    sub x21, x21, #16
    NEXT

Lvalues_put_var_ref1:
    mov w1, #1
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x19
    CALL_C js_asm_get_var_ref_slot
    mov x10, x0
    ldp x3, x4, [x21, #-16]
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    sub x21, x21, #16
    NEXT

Lvalues_put_var_ref2:
    mov w1, #2
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x19
    CALL_C js_asm_get_var_ref_slot
    mov x10, x0
    ldp x3, x4, [x21, #-16]
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    sub x21, x21, #16
    NEXT

Lvalues_put_var_ref3:
    mov w1, #3
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x19
    CALL_C js_asm_get_var_ref_slot
    mov x10, x0
    ldp x3, x4, [x21, #-16]
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    sub x21, x21, #16
    NEXT

Lvalues_set_var_ref:
    ldrh w1, [x20], #2
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x19
    CALL_C js_asm_get_var_ref_slot
    mov x10, x0
    ldp x3, x4, [x21, #-16]
    VALUES_DUP
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    NEXT

Lvalues_set_var_ref0:
    mov w1, #0
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x19
    CALL_C js_asm_get_var_ref_slot
    mov x10, x0
    ldp x3, x4, [x21, #-16]
    VALUES_DUP
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    NEXT

Lvalues_set_var_ref1:
    mov w1, #1
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x19
    CALL_C js_asm_get_var_ref_slot
    mov x10, x0
    ldp x3, x4, [x21, #-16]
    VALUES_DUP
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    NEXT

Lvalues_set_var_ref2:
    mov w1, #2
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x19
    CALL_C js_asm_get_var_ref_slot
    mov x10, x0
    ldp x3, x4, [x21, #-16]
    VALUES_DUP
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    NEXT

Lvalues_set_var_ref3:
    mov w1, #3
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x19
    CALL_C js_asm_get_var_ref_slot
    mov x10, x0
    ldp x3, x4, [x21, #-16]
    VALUES_DUP
    ldp x1, x2, [x10]
    stp x3, x4, [x10]
    VALUES_FREE
    NEXT

Lvalues_set_loc_uninitialized:
    ldrh w1, [x20], #2
    add x10, x25, x1, lsl #4
    ldp x1, x2, [x10]
    mov x3, #0
    mov x4, #4
    stp x3, x4, [x10]
    VALUES_FREE
    NEXT

.purgem VALUES_DUP
.purgem VALUES_FREE
