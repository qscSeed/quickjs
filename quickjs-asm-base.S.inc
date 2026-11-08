/* Base handlers: no generic C opcode fallback. MIT license. */

Lbase_nop:
    NEXT

Lbase_push_i32:
    ldr w0, [x20], #4
    mov x1, #0
    stp x0, x1, [x21], #16
    NEXT

Lbase_push_i8:
    ldrsb w0, [x20], #1
    mov x1, #0
    stp x0, x1, [x21], #16
    NEXT

Lbase_push_i16:
    ldrsh w0, [x20], #2
    mov x1, #0
    stp x0, x1, [x21], #16
    NEXT

Lbase_push_bigint_i32:
    ldrsw x0, [x20], #4
    mov x1, #7
    stp x0, x1, [x21], #16
    NEXT

Lbase_push_minus1:
    mov w0, #-1
    mov x1, #0
    stp x0, x1, [x21], #16
    NEXT

Lbase_push_0:
    mov w0, #0
    mov x1, #0
    stp x0, x1, [x21], #16
    NEXT

Lbase_push_1:
    mov w0, #1
    mov x1, #0
    stp x0, x1, [x21], #16
    NEXT

Lbase_push_2:
    mov w0, #2
    mov x1, #0
    stp x0, x1, [x21], #16
    NEXT

Lbase_push_3:
    mov w0, #3
    mov x1, #0
    stp x0, x1, [x21], #16
    NEXT

Lbase_push_4:
    mov w0, #4
    mov x1, #0
    stp x0, x1, [x21], #16
    NEXT

Lbase_push_5:
    mov w0, #5
    mov x1, #0
    stp x0, x1, [x21], #16
    NEXT

Lbase_push_6:
    mov w0, #6
    mov x1, #0
    stp x0, x1, [x21], #16
    NEXT

Lbase_push_7:
    mov w0, #7
    mov x1, #0
    stp x0, x1, [x21], #16
    NEXT

Lbase_undefined:
    mov x0, #0
    mov x1, #3
    stp x0, x1, [x21], #16
    NEXT

Lbase_null:
    mov x0, #0
    mov x1, #2
    stp x0, x1, [x21], #16
    NEXT

Lbase_push_false:
    mov x0, #0
    mov x1, #1
    stp x0, x1, [x21], #16
    NEXT

Lbase_push_true:
    mov x0, #1
    mov x1, #1
    stp x0, x1, [x21], #16
    NEXT

Lbase_push_const:
    ldr w9, [x20], #4
    add x9, x27, x9, lsl #4
    ldp x0, x1, [x9]
    tbz x1, #63, 1f
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
    1:
    stp x0, x1, [x21], #16
    NEXT

Lbase_push_const8:
    ldrb w9, [x20], #1
    add x9, x27, x9, lsl #4
    ldp x0, x1, [x9]
    tbz x1, #63, 1f
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
    1:
    stp x0, x1, [x21], #16
    NEXT

Lbase_get_loc:
    ldrh w9, [x20], #2
    add x9, x25, x9, lsl #4
    ldp x0, x1, [x9]
    tbz x1, #63, 1f
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
    1:
    stp x0, x1, [x21], #16
    NEXT

Lbase_get_loc8:
    ldrb w9, [x20], #1
    add x9, x25, x9, lsl #4
    ldp x0, x1, [x9]
    tbz x1, #63, 1f
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
    1:
    stp x0, x1, [x21], #16
    NEXT

Lbase_get_loc0:
    mov w9, #0
    add x9, x25, x9, lsl #4
    ldp x0, x1, [x9]
    tbz x1, #63, 1f
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
    1:
    stp x0, x1, [x21], #16
    NEXT

Lbase_get_loc1:
    mov w9, #1
    add x9, x25, x9, lsl #4
    ldp x0, x1, [x9]
    tbz x1, #63, 1f
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
    1:
    stp x0, x1, [x21], #16
    NEXT

Lbase_get_loc2:
    mov w9, #2
    add x9, x25, x9, lsl #4
    ldp x0, x1, [x9]
    tbz x1, #63, 1f
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
    1:
    stp x0, x1, [x21], #16
    NEXT

Lbase_get_loc3:
    mov w9, #3
    add x9, x25, x9, lsl #4
    ldp x0, x1, [x9]
    tbz x1, #63, 1f
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
    1:
    stp x0, x1, [x21], #16
    NEXT

Lbase_get_arg:
    ldrh w9, [x20], #2
    add x9, x26, x9, lsl #4
    ldp x0, x1, [x9]
    tbz x1, #63, 1f
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
    1:
    stp x0, x1, [x21], #16
    NEXT

Lbase_get_arg0:
    mov w9, #0
    add x9, x26, x9, lsl #4
    ldp x0, x1, [x9]
    tbz x1, #63, 1f
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
    1:
    stp x0, x1, [x21], #16
    NEXT

Lbase_get_arg1:
    mov w9, #1
    add x9, x26, x9, lsl #4
    ldp x0, x1, [x9]
    tbz x1, #63, 1f
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
    1:
    stp x0, x1, [x21], #16
    NEXT

Lbase_get_arg2:
    mov w9, #2
    add x9, x26, x9, lsl #4
    ldp x0, x1, [x9]
    tbz x1, #63, 1f
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
    1:
    stp x0, x1, [x21], #16
    NEXT

Lbase_get_arg3:
    mov w9, #3
    add x9, x26, x9, lsl #4
    ldp x0, x1, [x9]
    tbz x1, #63, 1f
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
    1:
    stp x0, x1, [x21], #16
    NEXT

Lbase_dup:
    sub x9, x21, #16
    ldp x0, x1, [x9]
    tbz x1, #63, 1f
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
    1:
    stp x0, x1, [x21], #16
    NEXT

Lbase_swap:
    ldp x0, x1, [x21, #-32]
    ldp x2, x3, [x21, #-16]
    stp x2, x3, [x21, #-32]
    stp x0, x1, [x21, #-16]
    NEXT

Lbase_swap2:
    ldp x0, x1, [x21, #-64]
    ldp x2, x3, [x21, #-48]
    ldp x4, x5, [x21, #-32]
    ldp x6, x7, [x21, #-16]
    stp x4, x5, [x21, #-64]
    stp x6, x7, [x21, #-48]
    stp x0, x1, [x21, #-32]
    stp x2, x3, [x21, #-16]
    NEXT

Lbase_perm3:
    ldp x0, x1, [x21, #-48]
    ldp x2, x3, [x21, #-32]
    ldp x4, x5, [x21, #-16]
    stp x2, x3, [x21, #-48]
    stp x0, x1, [x21, #-32]
    stp x4, x5, [x21, #-16]
    NEXT

Lbase_rot3l:
    ldp x0, x1, [x21, #-48]
    ldp x2, x3, [x21, #-32]
    ldp x4, x5, [x21, #-16]
    stp x2, x3, [x21, #-48]
    stp x4, x5, [x21, #-32]
    stp x0, x1, [x21, #-16]
    NEXT

Lbase_rot3r:
    ldp x0, x1, [x21, #-48]
    ldp x2, x3, [x21, #-32]
    ldp x4, x5, [x21, #-16]
    stp x4, x5, [x21, #-48]
    stp x0, x1, [x21, #-32]
    stp x2, x3, [x21, #-16]
    NEXT

Lbase_goto:
    ldrsw x9, [x20]
    add x20, x20, x9
    POLL_NEXT

Lbase_goto16:
    ldrsh x9, [x20]
    add x20, x20, x9
    POLL_NEXT

Lbase_goto8:
    ldrsb x9, [x20]
    add x20, x20, x9
    POLL_NEXT

Lbase_if_true:
    ldp x10, x11, [x21, #-16]
    cmp x11, #3
    b.hi 1f
    sub x21, x21, #16
    b 2f
    1:
    stp x20, x21, [x19, #JS_ASM_PC]
    ldr x0, [x19, #JS_ASM_CTX]
    mov x1, x10
    mov x2, x11
    CALL_C js_asm_truthy
    str w0, [sp, #112]
    ldp x1, x2, [x21, #-16]!
    mov x0, x19
    CALL_C js_asm_free_value
    ldr w10, [sp, #112]
    2:
    cmp w10, #0
    cset w10, ne
    ldrsw x9, [x20]
    mov x11, #4
    cmp w10, #0
    csel x9, x9, x11, ne
    add x20, x20, x9
    POLL_NEXT

Lbase_if_false:
    ldp x10, x11, [x21, #-16]
    cmp x11, #3
    b.hi 1f
    sub x21, x21, #16
    b 2f
    1:
    stp x20, x21, [x19, #JS_ASM_PC]
    ldr x0, [x19, #JS_ASM_CTX]
    mov x1, x10
    mov x2, x11
    CALL_C js_asm_truthy
    str w0, [sp, #112]
    ldp x1, x2, [x21, #-16]!
    mov x0, x19
    CALL_C js_asm_free_value
    ldr w10, [sp, #112]
    2:
    cmp w10, #0
    cset w10, eq
    ldrsw x9, [x20]
    mov x11, #4
    cmp w10, #0
    csel x9, x9, x11, ne
    add x20, x20, x9
    POLL_NEXT

Lbase_if_true8:
    ldp x10, x11, [x21, #-16]
    cmp x11, #3
    b.hi 1f
    sub x21, x21, #16
    b 2f
    1:
    stp x20, x21, [x19, #JS_ASM_PC]
    ldr x0, [x19, #JS_ASM_CTX]
    mov x1, x10
    mov x2, x11
    CALL_C js_asm_truthy
    str w0, [sp, #112]
    ldp x1, x2, [x21, #-16]!
    mov x0, x19
    CALL_C js_asm_free_value
    ldr w10, [sp, #112]
    2:
    cmp w10, #0
    cset w10, ne
    ldrsb x9, [x20]
    mov x11, #1
    cmp w10, #0
    csel x9, x9, x11, ne
    add x20, x20, x9
    POLL_NEXT

Lbase_if_false8:
    ldp x10, x11, [x21, #-16]
    cmp x11, #3
    b.hi 1f
    sub x21, x21, #16
    b 2f
    1:
    stp x20, x21, [x19, #JS_ASM_PC]
    ldr x0, [x19, #JS_ASM_CTX]
    mov x1, x10
    mov x2, x11
    CALL_C js_asm_truthy
    str w0, [sp, #112]
    ldp x1, x2, [x21, #-16]!
    mov x0, x19
    CALL_C js_asm_free_value
    ldr w10, [sp, #112]
    2:
    cmp w10, #0
    cset w10, eq
    ldrsb x9, [x20]
    mov x11, #1
    cmp w10, #0
    csel x9, x9, x11, ne
    add x20, x20, x9
    POLL_NEXT

Lbase_catch:
    ldrsw x9, [x20]
    add x0, x20, x9
    sub x0, x0, x24
    mov w0, w0
    mov x1, #5
    add x20, x20, #4
    stp x0, x1, [x21], #16
    NEXT

Lbase_gosub:
    ldrsw x9, [x20]
    add x0, x20, #4
    sub x0, x0, x24
    mov w0, w0
    mov x1, #0
    add x20, x20, x9
    stp x0, x1, [x21], #16
    NEXT

Lbase_ret:
    ldp x9, x10, [x21, #-16]
    cbnz x10, Lbad_ret
    mov w9, w9
    ldr x10, [x19, #JS_ASM_BYTE_CODE_LEN]
    cmp x9, x10
    b.hs Lbad_ret
    sub x21, x21, #16
    add x20, x24, x9
    NEXT

Lbase_return:
    ldp x9, x10, [x21, #-16]!
    stp x9, x10, [x19, #JS_ASM_RESULT]
    mov w0, #JS_ASM_DONE
    b Lexit

Lbase_return_undef:
    mov x9, #0
    mov x10, #3
    stp x9, x10, [x19, #JS_ASM_RESULT]
    mov w0, #JS_ASM_DONE
    b Lexit
