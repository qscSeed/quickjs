/* Base handlers: no generic C opcode fallback. MIT license. */

/* Cached producers spill once, then fall through to the ordinary load body. */
.macro CACHE_LOAD_ENTRY name
#ifdef JS_ASM_TOS_CACHE
Lcache_load_\name:
    stp x0, x1, [JS_ASM_REG_SP, #-16]
#endif
.endm

Lbase_nop:
    NEXT

CACHE_LOAD_ENTRY push_i32
Lbase_push_i32:
    ldr w0, [JS_ASM_REG_PC], #4
    mov x1, #0
    PUSH_VALUE

CACHE_LOAD_ENTRY push_i8
Lbase_push_i8:
    ldrsb w0, [JS_ASM_REG_PC], #1
    mov x1, #0
    PUSH_VALUE

CACHE_LOAD_ENTRY push_i16
Lbase_push_i16:
    ldrsh w0, [JS_ASM_REG_PC], #2
    mov x1, #0
    PUSH_VALUE

CACHE_LOAD_ENTRY push_bigint_i32
Lbase_push_bigint_i32:
    ldrsw x0, [JS_ASM_REG_PC], #4
    mov x1, #7
    PUSH_VALUE

CACHE_LOAD_ENTRY push_minus1
Lbase_push_minus1:
    mov w0, #-1
    mov x1, #0
    PUSH_VALUE

CACHE_LOAD_ENTRY push_0
Lbase_push_0:
    mov w0, #0
    mov x1, #0
    PUSH_VALUE

CACHE_LOAD_ENTRY push_1
Lbase_push_1:
    mov w0, #1
    mov x1, #0
    PUSH_VALUE

CACHE_LOAD_ENTRY push_2
Lbase_push_2:
    mov w0, #2
    mov x1, #0
    PUSH_VALUE

CACHE_LOAD_ENTRY push_3
Lbase_push_3:
    mov w0, #3
    mov x1, #0
    PUSH_VALUE

CACHE_LOAD_ENTRY push_4
Lbase_push_4:
    mov w0, #4
    mov x1, #0
    PUSH_VALUE

CACHE_LOAD_ENTRY push_5
Lbase_push_5:
    mov w0, #5
    mov x1, #0
    PUSH_VALUE

CACHE_LOAD_ENTRY push_6
Lbase_push_6:
    mov w0, #6
    mov x1, #0
    PUSH_VALUE

CACHE_LOAD_ENTRY push_7
Lbase_push_7:
    mov w0, #7
    mov x1, #0
    PUSH_VALUE

CACHE_LOAD_ENTRY undefined
Lbase_undefined:
    mov x0, #0
    mov x1, #3
    PUSH_VALUE

CACHE_LOAD_ENTRY null
Lbase_null:
    mov x0, #0
    mov x1, #2
    PUSH_VALUE

CACHE_LOAD_ENTRY push_false
Lbase_push_false:
    mov x0, #0
    mov x1, #1
    PUSH_VALUE

CACHE_LOAD_ENTRY push_true
Lbase_push_true:
    mov x0, #1
    mov x1, #1
    PUSH_VALUE

CACHE_LOAD_ENTRY push_const
Lbase_push_const:
    ldr w9, [JS_ASM_REG_PC], #4
    add x9, JS_ASM_REG_CONSTANTS, x9, lsl #4
    ldp x0, x1, [x9]
    tbz x1, #63, 1f
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
    1:
    PUSH_VALUE

CACHE_LOAD_ENTRY push_const8
Lbase_push_const8:
    ldrb w9, [JS_ASM_REG_PC], #1
    add x9, JS_ASM_REG_CONSTANTS, x9, lsl #4
    ldp x0, x1, [x9]
    tbz x1, #63, 1f
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
    1:
    PUSH_VALUE

CACHE_LOAD_ENTRY get_loc
Lbase_get_loc:
    ldrh w9, [JS_ASM_REG_PC], #2
    add x9, JS_ASM_REG_LOCALS, x9, lsl #4
    ldp x0, x1, [x9]
    tbz x1, #63, 1f
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
    1:
    PUSH_VALUE

CACHE_LOAD_ENTRY get_loc8
Lbase_get_loc8:
    ldrb w9, [JS_ASM_REG_PC], #1
    add x9, JS_ASM_REG_LOCALS, x9, lsl #4
    ldp x0, x1, [x9]
    tbz x1, #63, 1f
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
    1:
    PUSH_VALUE

CACHE_LOAD_ENTRY get_loc0
Lbase_get_loc0:
    ldp x0, x1, [JS_ASM_REG_LOCALS, #0]
    tbz x1, #63, 1f
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
    1:
    PUSH_VALUE

CACHE_LOAD_ENTRY get_loc1
Lbase_get_loc1:
    ldp x0, x1, [JS_ASM_REG_LOCALS, #16]
    tbz x1, #63, 1f
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
    1:
    PUSH_VALUE

CACHE_LOAD_ENTRY get_loc2
Lbase_get_loc2:
    ldp x0, x1, [JS_ASM_REG_LOCALS, #32]
    tbz x1, #63, 1f
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
    1:
    PUSH_VALUE

CACHE_LOAD_ENTRY get_loc3
Lbase_get_loc3:
    ldp x0, x1, [JS_ASM_REG_LOCALS, #48]
    tbz x1, #63, 1f
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
    1:
    PUSH_VALUE

CACHE_LOAD_ENTRY get_arg
Lbase_get_arg:
    ldrh w9, [JS_ASM_REG_PC], #2
    add x9, JS_ASM_REG_ARGS, x9, lsl #4
    ldp x0, x1, [x9]
    tbz x1, #63, 1f
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
    1:
    PUSH_VALUE

CACHE_LOAD_ENTRY get_arg0
Lbase_get_arg0:
    ldp x0, x1, [JS_ASM_REG_ARGS, #0]
    tbz x1, #63, 1f
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
    1:
    PUSH_VALUE

CACHE_LOAD_ENTRY get_arg1
Lbase_get_arg1:
    ldp x0, x1, [JS_ASM_REG_ARGS, #16]
    tbz x1, #63, 1f
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
    1:
    PUSH_VALUE

CACHE_LOAD_ENTRY get_arg2
Lbase_get_arg2:
    ldp x0, x1, [JS_ASM_REG_ARGS, #32]
    tbz x1, #63, 1f
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
    1:
    PUSH_VALUE

CACHE_LOAD_ENTRY get_arg3
Lbase_get_arg3:
    ldp x0, x1, [JS_ASM_REG_ARGS, #48]
    tbz x1, #63, 1f
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
    1:
    PUSH_VALUE

CACHE_LOAD_ENTRY dup
Lbase_dup:
    sub x9, JS_ASM_REG_SP, #16
    ldp x0, x1, [x9]
    tbz x1, #63, 1f
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
    1:
    PUSH_VALUE

Lbase_swap:
    ldp x0, x1, [JS_ASM_REG_SP, #-32]
    ldp x2, x3, [JS_ASM_REG_SP, #-16]
    stp x2, x3, [JS_ASM_REG_SP, #-32]
    stp x0, x1, [JS_ASM_REG_SP, #-16]
    NEXT

Lbase_swap2:
    ldp x0, x1, [JS_ASM_REG_SP, #-64]
    ldp x2, x3, [JS_ASM_REG_SP, #-48]
    ldp x4, x5, [JS_ASM_REG_SP, #-32]
    ldp x6, x7, [JS_ASM_REG_SP, #-16]
    stp x4, x5, [JS_ASM_REG_SP, #-64]
    stp x6, x7, [JS_ASM_REG_SP, #-48]
    stp x0, x1, [JS_ASM_REG_SP, #-32]
    stp x2, x3, [JS_ASM_REG_SP, #-16]
    NEXT

Lbase_perm3:
    ldp x0, x1, [JS_ASM_REG_SP, #-48]
    ldp x2, x3, [JS_ASM_REG_SP, #-32]
    ldp x4, x5, [JS_ASM_REG_SP, #-16]
    stp x2, x3, [JS_ASM_REG_SP, #-48]
    stp x0, x1, [JS_ASM_REG_SP, #-32]
    stp x4, x5, [JS_ASM_REG_SP, #-16]
    NEXT

Lbase_rot3l:
    ldp x0, x1, [JS_ASM_REG_SP, #-48]
    ldp x2, x3, [JS_ASM_REG_SP, #-32]
    ldp x4, x5, [JS_ASM_REG_SP, #-16]
    stp x2, x3, [JS_ASM_REG_SP, #-48]
    stp x4, x5, [JS_ASM_REG_SP, #-32]
    stp x0, x1, [JS_ASM_REG_SP, #-16]
    NEXT

Lbase_rot3r:
    ldp x0, x1, [JS_ASM_REG_SP, #-48]
    ldp x2, x3, [JS_ASM_REG_SP, #-32]
    ldp x4, x5, [JS_ASM_REG_SP, #-16]
    stp x4, x5, [JS_ASM_REG_SP, #-48]
    stp x0, x1, [JS_ASM_REG_SP, #-32]
    stp x2, x3, [JS_ASM_REG_SP, #-16]
    NEXT

Lbase_goto:
    ldrsw x9, [JS_ASM_REG_PC]
    add JS_ASM_REG_PC, JS_ASM_REG_PC, x9
    POLL_NEXT

Lbase_goto16:
    ldrsh x9, [JS_ASM_REG_PC]
    add JS_ASM_REG_PC, JS_ASM_REG_PC, x9
    POLL_NEXT

Lbase_goto8:
    ldrsb x9, [JS_ASM_REG_PC]
    add JS_ASM_REG_PC, JS_ASM_REG_PC, x9
    POLL_NEXT

Lbase_if_true:
    ldp x10, x11, [JS_ASM_REG_SP, #-16]
    cmp x11, #3
    b.hi Ltruthy_branch_if_true
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
Lbranch_truth_ready_if_true:
    ldrsw x9, [JS_ASM_REG_PC]
    cbz w10, Lbranch_not_taken_if_true
    add JS_ASM_REG_PC, JS_ASM_REG_PC, x9
    b Lbranch_truth_end_if_true
Lbranch_not_taken_if_true:
    add JS_ASM_REG_PC, JS_ASM_REG_PC, #4
Lbranch_truth_end_if_true:
    POLL_NEXT
Lbranch_truth_slow_if_true:
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_CONTEXT
    mov x1, x10
    mov x2, x11
    CALL_C js_asm_truthy
    str w0, [JS_ASM_REG_STATE, #(JS_ASM_SCRATCH + 16)]
    ldp x1, x2, [JS_ASM_REG_SP, #-16]!
    RELEASE_VALUE
    ldr w10, [JS_ASM_REG_STATE, #(JS_ASM_SCRATCH + 16)]
    b Lbranch_truth_ready_if_true


Lbase_if_false:
    ldp x10, x11, [JS_ASM_REG_SP, #-16]
    cmp x11, #3
    b.hi Ltruthy_branch_if_false
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
Lbranch_truth_ready_if_false:
    ldrsw x9, [JS_ASM_REG_PC]
    cbnz w10, Lbranch_not_taken_if_false
    add JS_ASM_REG_PC, JS_ASM_REG_PC, x9
    b Lbranch_truth_end_if_false
Lbranch_not_taken_if_false:
    add JS_ASM_REG_PC, JS_ASM_REG_PC, #4
Lbranch_truth_end_if_false:
    POLL_NEXT
Lbranch_truth_slow_if_false:
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_CONTEXT
    mov x1, x10
    mov x2, x11
    CALL_C js_asm_truthy
    str w0, [JS_ASM_REG_STATE, #(JS_ASM_SCRATCH + 16)]
    ldp x1, x2, [JS_ASM_REG_SP, #-16]!
    RELEASE_VALUE
    ldr w10, [JS_ASM_REG_STATE, #(JS_ASM_SCRATCH + 16)]
    b Lbranch_truth_ready_if_false


Lbase_if_true8:
    ldp x10, x11, [JS_ASM_REG_SP, #-16]
    cmp x11, #3
    b.hi Ltruthy_branch_if_true8
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
Lbranch_truth_ready_if_true8:
    ldrsb x9, [JS_ASM_REG_PC]
    cbz w10, Lbranch_not_taken_if_true8
    add JS_ASM_REG_PC, JS_ASM_REG_PC, x9
    b Lbranch_truth_end_if_true8
Lbranch_not_taken_if_true8:
    add JS_ASM_REG_PC, JS_ASM_REG_PC, #1
Lbranch_truth_end_if_true8:
    POLL_NEXT
Lbranch_truth_slow_if_true8:
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_CONTEXT
    mov x1, x10
    mov x2, x11
    CALL_C js_asm_truthy
    str w0, [JS_ASM_REG_STATE, #(JS_ASM_SCRATCH + 16)]
    ldp x1, x2, [JS_ASM_REG_SP, #-16]!
    RELEASE_VALUE
    ldr w10, [JS_ASM_REG_STATE, #(JS_ASM_SCRATCH + 16)]
    b Lbranch_truth_ready_if_true8


Lbase_if_false8:
    ldp x10, x11, [JS_ASM_REG_SP, #-16]
    cmp x11, #3
    b.hi Ltruthy_branch_if_false8
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
Lbranch_truth_ready_if_false8:
    ldrsb x9, [JS_ASM_REG_PC]
    cbnz w10, Lbranch_not_taken_if_false8
    add JS_ASM_REG_PC, JS_ASM_REG_PC, x9
    b Lbranch_truth_end_if_false8
Lbranch_not_taken_if_false8:
    add JS_ASM_REG_PC, JS_ASM_REG_PC, #1
Lbranch_truth_end_if_false8:
    POLL_NEXT
Lbranch_truth_slow_if_false8:
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_CONTEXT
    mov x1, x10
    mov x2, x11
    CALL_C js_asm_truthy
    str w0, [JS_ASM_REG_STATE, #(JS_ASM_SCRATCH + 16)]
    ldp x1, x2, [JS_ASM_REG_SP, #-16]!
    RELEASE_VALUE
    ldr w10, [JS_ASM_REG_STATE, #(JS_ASM_SCRATCH + 16)]
    b Lbranch_truth_ready_if_false8


Lbase_catch:
    ldrsw x9, [JS_ASM_REG_PC]
    add x0, JS_ASM_REG_PC, x9
    ldr x12, [JS_ASM_REG_STATE, #JS_ASM_STATE_B]
    ldr x12, [x12, #JS_ASM_B_CODE]
    sub x0, x0, x12
    mov w0, w0
    mov x1, #5
    add JS_ASM_REG_PC, JS_ASM_REG_PC, #4
    PUSH_VALUE

Lbase_gosub:
    ldrsw x9, [JS_ASM_REG_PC]
    add x0, JS_ASM_REG_PC, #4
    ldr x12, [JS_ASM_REG_STATE, #JS_ASM_STATE_B]
    ldr x12, [x12, #JS_ASM_B_CODE]
    sub x0, x0, x12
    mov w0, w0
    mov x1, #0
    add JS_ASM_REG_PC, JS_ASM_REG_PC, x9
    PUSH_VALUE

Lbase_ret:
    ldp x9, x10, [JS_ASM_REG_SP, #-16]
    cbnz x10, Lbad_ret
    mov w9, w9
    ldr x10, [JS_ASM_REG_STATE, #JS_ASM_STATE_B]
    ldr w10, [x10, #JS_ASM_B_CODE_LEN]
    cmp x9, x10
    b.hs Lbad_ret
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    ldr x12, [JS_ASM_REG_STATE, #JS_ASM_STATE_B]
    ldr x12, [x12, #JS_ASM_B_CODE]
    add JS_ASM_REG_PC, x12, x9
    NEXT

Lbase_return:
    ldp x9, x10, [JS_ASM_REG_SP, #-16]!
    stp x9, x10, [JS_ASM_REG_STATE, #JS_ASM_RESULT]
    mov w0, #JS_ASM_DONE
    b Lexit

Lbase_return_undef:
    mov x9, #0
    mov x10, #3
    stp x9, x10, [JS_ASM_REG_STATE, #JS_ASM_RESULT]
    mov w0, #JS_ASM_DONE
    b Lexit
