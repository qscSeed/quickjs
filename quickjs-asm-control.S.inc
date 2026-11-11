/* Per-op function/control/resource handlers. No opcode C dispatch. */

LLVM_plain_invalid

LLVM_plain_fclosure

LLVM_plain_fclosure8

LLVM_plain_push_this

LLVM_plain_special_object

LLVM_plain_rest

LLVM_plain_call

LLVM_plain_tail_call

LLVM_plain_call_method

LLVM_plain_tail_call_method

Lcontrol_call_constructor:
    ldrh w1, [JS_ASM_REG_PC], #2
    sub x2, JS_ASM_REG_SP, x1, lsl #4
    stp x1, x2, [JS_ASM_REG_STATE, #JS_ASM_SCRATCH]
    mov x6, x2
    mov w5, w1
    ldp x1, x2, [x6, #-32]
    ldp x3, x4, [x6, #-16]
    cmn x2, #1
    b.ne Lconstructor_generic
    ldrh w9, [x1, #JS_ASM_OBJECT_CLASS]
    cmp w9, #JS_ASM_CLASS_BYTECODE
    b.ne Lconstructor_generic
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_prepare_base_constructor
    cmp x1, #6
    b.eq Lexception
    cmp x1, #4
    b.eq Lconstructor_reload_generic
    stp x0, x1, [JS_ASM_REG_STATE, #(JS_ASM_SCRATCH + 16)]
    mov x3, x0
    mov x4, x1
    ldp x5, x6, [JS_ASM_REG_STATE, #JS_ASM_SCRATCH]
    ldp x1, x2, [x6, #-32]
    ldr x7, [x6, #-16]
    adr x16, Lconstructor_abandon_prepared
    bl Ljs_constructor_enter
Lconstructor_resume:
    cmn x1, #1
    b.eq Lconstructor_keep_return
    cmp x1, #6
    b.eq Lconstructor_keep_return
    // A primitive return selects the separately owned receiver.
    mov x2, x1
    mov x1, x0
    RELEASE_VALUE
    ldp x0, x1, [JS_ASM_REG_STATE, #(JS_ASM_SCRATCH + 16)]
    b Lconstructor_finished
Lconstructor_keep_return:
    stp x0, x1, [sp, #-16]!
    ldp x1, x2, [JS_ASM_REG_STATE, #(JS_ASM_SCRATCH + 16)]
    RELEASE_VALUE
    ldp x0, x1, [sp], #16
    b Lconstructor_finished
Lconstructor_abandon_prepared:
    ldp x1, x2, [JS_ASM_REG_STATE, #(JS_ASM_SCRATCH + 16)]
    RELEASE_VALUE
Lconstructor_reload_generic:
    ldp x5, x6, [JS_ASM_REG_STATE, #JS_ASM_SCRATCH]
    ldp x1, x2, [x6, #-32]
    ldp x3, x4, [x6, #-16]
Lconstructor_generic:
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_call_constructor
Lconstructor_finished:
    cmp x1, #6
    b.eq Lexception
    stp x0, x1, [JS_ASM_REG_STATE, #(JS_ASM_SCRATCH + 16)]
    ldp x2, x1, [JS_ASM_REG_STATE, #JS_ASM_SCRATCH]
    sub x1, x1, #32
    add w2, w2, #2
    RELEASE_RANGE
    ldr JS_ASM_REG_SP, [JS_ASM_REG_STATE, #(JS_ASM_SCRATCH + 8)]
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #32
    ldp x0, x1, [JS_ASM_REG_STATE, #(JS_ASM_SCRATCH + 16)]
    stp x0, x1, [JS_ASM_REG_SP], #16
    NEXT

LLVM_plain_call0

LLVM_plain_call1

LLVM_plain_call2

LLVM_plain_call3

Lcontrol_eval:
    ldrh w9, [JS_ASM_REG_PC], #2
    ldrh w3, [JS_ASM_REG_PC], #2
    sub x10, JS_ASM_REG_SP, x9, lsl #4
    stp x9, x10, [JS_ASM_REG_STATE, #JS_ASM_SCRATCH]
    str w3, [JS_ASM_REG_STATE, #(JS_ASM_SCRATCH + 16)]
    ldp x1, x2, [x10, #-16]
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_is_eval
    cbnz w0, 1f
    ldp x3, x4, [JS_ASM_REG_STATE, #JS_ASM_SCRATCH]
    ldp x1, x2, [x4, #-16]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_call
    b 3f
1:
    ldp x9, x10, [JS_ASM_REG_STATE, #JS_ASM_SCRATCH]
    cbz w9, 2f
    ldp x1, x2, [x10]
    b 4f
2:
    mov x1, #0
    mov x2, #3
4:
    ldr w3, [JS_ASM_REG_STATE, #(JS_ASM_SCRATCH + 16)]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_eval_value
3:
    cmp x1, #6
    b.eq Lexception
    stp x0, x1, [JS_ASM_REG_STATE, #(JS_ASM_SCRATCH + 16)]
    ldp x2, x1, [JS_ASM_REG_STATE, #JS_ASM_SCRATCH]
    sub x1, x1, #16
    add w2, w2, #1
    RELEASE_RANGE
    ldr JS_ASM_REG_SP, [JS_ASM_REG_STATE, #(JS_ASM_SCRATCH + 8)]
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    ldp x0, x1, [JS_ASM_REG_STATE, #(JS_ASM_SCRATCH + 16)]
    stp x0, x1, [JS_ASM_REG_SP], #16
    NEXT

Lcontrol_array_from:
    ldrh w1, [JS_ASM_REG_PC], #2
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, x1, lsl #4
    mov x2, JS_ASM_REG_SP
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_array
    cmp x1, #6
    b.eq Lexception
    stp x0, x1, [JS_ASM_REG_SP], #16
    NEXT

Lcontrol_apply:
    ldrh w1, [JS_ASM_REG_PC], #2
    ldp x2, x3, [JS_ASM_REG_SP, #-48]
    sub x4, JS_ASM_REG_SP, #32
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_apply
    cmp x1, #6
    b.eq Lexception
    stp x0, x1, [JS_ASM_REG_STATE, #(JS_ASM_SCRATCH + 16)]
    mov x0, JS_ASM_REG_STATE
    sub x1, JS_ASM_REG_SP, #48
    mov w2, #3
    RELEASE_RANGE
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #48
    ldp x0, x1, [JS_ASM_REG_STATE, #(JS_ASM_SCRATCH + 16)]
    stp x0, x1, [JS_ASM_REG_SP], #16
    NEXT

Lcontrol_apply_eval:
    ldrh w9, [JS_ASM_REG_PC], #2
    sub sp, sp, #64
    str w9, [sp]
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    add x3, sp, #8
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_build_args
    cbz x0, 5f
    str x0, [sp, #16]
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_is_eval
    cbnz w0, 1f
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    ldr w3, [sp, #8]
    ldr x4, [sp, #16]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_call
    b 3f
1:
    ldr w9, [sp, #8]
    cbz w9, 2f
    ldr x10, [sp, #16]
    ldp x1, x2, [x10]
    b 4f
2:
    mov x1, #0
    mov x2, #3
4:
    ldr w3, [sp]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_eval_value
3:
    stp x0, x1, [sp, #32]
    ldr x1, [sp, #16]
    ldr w2, [sp, #8]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_free_args
    ldp x0, x1, [sp, #32]
    .cfi_remember_state
    add sp, sp, #64
    cmp x1, #6
    b.eq Lexception
    stp x0, x1, [JS_ASM_REG_STATE, #(JS_ASM_SCRATCH + 16)]
    mov x0, JS_ASM_REG_STATE
    sub x1, JS_ASM_REG_SP, #32
    mov w2, #2
    RELEASE_RANGE
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #32
    ldp x0, x1, [JS_ASM_REG_STATE, #(JS_ASM_SCRATCH + 16)]
    stp x0, x1, [JS_ASM_REG_SP], #16
    NEXT
5:
    .cfi_restore_state
    add sp, sp, #64
    b Lexception

LLVM_plain_check_ctor_return

LLVM_plain_check_ctor

Lcontrol_init_ctor:
    ldr x9, [JS_ASM_REG_STATE, #JS_ASM_NEW_TARGET + 8]
    cmp x9, #3
    b.ne 1f
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_not_ctor
    b Lexception
    1:
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    ldr x9, [JS_ASM_REG_STATE, #JS_ASM_STATE_SF]
    ldp x1, x2, [x9, #8]
    CALL_C js_asm_control_super
    cmp x1, #6
    b.eq Lexception
    stp x0, x1, [JS_ASM_REG_STATE, #JS_ASM_SCRATCH]
    mov x2, x1
    mov x1, x0
    ldp x3, x4, [JS_ASM_REG_STATE, #JS_ASM_NEW_TARGET]
    ldr w5, [JS_ASM_REG_STATE, #JS_ASM_ARGC]
    ldr x6, [JS_ASM_REG_STATE, #JS_ASM_ARGV]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_constructor_copy
    stp x0, x1, [JS_ASM_REG_STATE, #(JS_ASM_SCRATCH + 16)]
    mov x0, JS_ASM_REG_STATE
    ldp x1, x2, [JS_ASM_REG_STATE, #JS_ASM_SCRATCH]
    RELEASE_VALUE
    ldp x0, x1, [JS_ASM_REG_STATE, #(JS_ASM_SCRATCH + 16)]
    cmp x1, #6
    b.eq Lexception
    stp x0, x1, [JS_ASM_REG_SP], #16
    NEXT

LLVM_plain_check_brand

LLVM_plain_add_brand

LLVM_plain_throw

LLVM_plain_throw_error

LLVM_plain_regexp

LLVM_plain_get_super

LLVM_plain_import

LLVM_plain_return_async

LLVM_plain_initial_yield

LLVM_plain_yield

LLVM_plain_yield_star

LLVM_plain_async_yield_star

LLVM_plain_await

LLVM_plain_using_dispose_init

Lcontrol_using_dispose:
    ldrh w9, [JS_ASM_REG_PC], #2
    add x9, JS_ASM_REG_LOCALS, x9, lsl #4
    ldp x1, x2, [x9]
    sub x10, x2, #2
    cmp x10, #2
    b.ls 5f
    ldp x3, x4, [x9, #16]
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_dispose_call
    cmp x1, #6
    b.eq 1f
    mov x2, x1
    mov x1, x0
    RELEASE_VALUE
    NEXT
1:
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_get_exception
    ldur x9, [JS_ASM_REG_SP, #-8]
    cmp x9, #4
    b.eq 4f
    stp x0, x1, [JS_ASM_REG_STATE, #(JS_ASM_SCRATCH + 16)]
    mov x3, x0
    mov x4, x1
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_suppressed
    stp x0, x1, [JS_ASM_REG_STATE, #JS_ASM_SCRATCH]
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    RELEASE_VALUE
    ldp x1, x2, [JS_ASM_REG_STATE, #(JS_ASM_SCRATCH + 16)]
    RELEASE_VALUE
    ldp x0, x1, [JS_ASM_REG_STATE, #JS_ASM_SCRATCH]
    cmp x1, #6
    b.ne 4f
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_get_exception
4:
    stp x0, x1, [JS_ASM_REG_SP, #-16]
5:
    NEXT

Lcontrol_using_dispose_async:
    ldrh w9, [JS_ASM_REG_PC], #2
    add x9, JS_ASM_REG_LOCALS, x9, lsl #4
    ldp x1, x2, [x9]
    sub x10, x2, #2
    cmp x10, #2
    b.ls 1f
    ldp x3, x4, [x9, #16]
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_dispose_call
    cmp x1, #6
    b.eq Lexception
    stp x0, x1, [JS_ASM_REG_SP], #16
    NEXT
1:
    mov x0, #0
    mov x1, #3
    stp x0, x1, [JS_ASM_REG_SP], #16
    NEXT

Lcontrol_using_dispose_merge:
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    cmp x2, #4
    b.ne 1f
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    stp x3, x4, [JS_ASM_REG_SP, #-16]
    NEXT
1:
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_suppressed
    stp x0, x1, [JS_ASM_REG_STATE, #JS_ASM_SCRATCH]
    mov x0, JS_ASM_REG_STATE
    sub x1, JS_ASM_REG_SP, #32
    mov w2, #2
    RELEASE_RANGE
    ldp x0, x1, [JS_ASM_REG_STATE, #JS_ASM_SCRATCH]
    cmp x1, #6
    b.ne 2f
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_get_exception
2:
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    stp x0, x1, [JS_ASM_REG_SP, #-16]
    NEXT

Lcontrol_using_dispose_end:
    ldp x1, x2, [JS_ASM_REG_SP, #-16]!
    cmp x2, #4
    b.eq 1f
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_throw
    b Lexception
    1:
    NEXT

LLVM_plain_using_check
