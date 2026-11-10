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

LLVM_plain_push_i32

LLVM_plain_push_i8

LLVM_plain_push_i16

CACHE_LOAD_ENTRY push_bigint_i32
Lbase_push_bigint_i32:
    ldrsw x0, [JS_ASM_REG_PC], #4
    mov x1, #7
    PUSH_VALUE

LLVM_plain_push_minus1

LLVM_plain_push_0

LLVM_plain_push_1

LLVM_plain_push_2

LLVM_plain_push_3

LLVM_plain_push_4

LLVM_plain_push_5

LLVM_plain_push_6

LLVM_plain_push_7

LLVM_plain_undefined

LLVM_plain_null

LLVM_plain_push_false

LLVM_plain_push_true

LLVM_plain_push_const

LLVM_plain_push_const8

LLVM_plain_get_loc

LLVM_plain_get_loc8

LLVM_plain_get_loc0

LLVM_plain_get_loc1

LLVM_plain_get_loc2

LLVM_plain_get_loc3

LLVM_plain_get_arg

LLVM_plain_get_arg0

LLVM_plain_get_arg1

LLVM_plain_get_arg2

LLVM_plain_get_arg3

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
