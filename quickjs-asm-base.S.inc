/* Base handlers: no generic C opcode fallback. MIT license. */

/* Cached producers spill once, then fall through to the ordinary load body. */
.macro CACHE_LOAD_ENTRY name
#ifdef JS_ASM_TOS_CACHE
Lcache_load_\name:
    stp x0, x1, [JS_ASM_REG_SP, #-16]
#endif
.endm

LLVM_plain_nop

LLVM_plain_push_i32

LLVM_plain_push_i8

LLVM_plain_push_i16

LLVM_plain_push_bigint_i32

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

LLVM_plain_dup

LLVM_plain_swap

LLVM_plain_swap2

LLVM_plain_perm3

LLVM_plain_rot3l

LLVM_plain_rot3r

LLVM_plain_goto

LLVM_plain_goto16

LLVM_plain_goto8

LLVM_plain_if_true

LLVM_plain_if_false

LLVM_plain_if_true8

LLVM_plain_if_false8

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
