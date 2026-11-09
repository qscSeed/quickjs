/* Per-op function/control/resource handlers. No opcode C dispatch. */

Lcontrol_invalid:
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
#ifdef JS_ASM_TOS_CACHE
    ldrb w1, [JS_ASM_REG_PC, #-1]
#else
    mov w1, w23
#endif
    CALL_C js_asm_control_invalid
    b Lexception

Lcontrol_fclosure:
    ldr w9, [JS_ASM_REG_PC], #4
    add x9, JS_ASM_REG_CONSTANTS, x9, lsl #4
    ldp x1, x2, [x9]
    tbz x2, #63, 1f
    ldur w9, [x1, #-4]
    add w9, w9, #1
    stur w9, [x1, #-4]
    1:
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_closure
    stp x0, x1, [JS_ASM_REG_SP], #16
    cmp x1, #6
    b.eq Lexception
    NEXT

Lcontrol_fclosure8:
    ldrb w9, [JS_ASM_REG_PC], #1
    add x9, JS_ASM_REG_CONSTANTS, x9, lsl #4
    ldp x1, x2, [x9]
    tbz x2, #63, 1f
    ldur w9, [x1, #-4]
    add w9, w9, #1
    stur w9, [x1, #-4]
    1:
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_closure
    stp x0, x1, [JS_ASM_REG_SP], #16
    cmp x1, #6
    b.eq Lexception
    NEXT

Lcontrol_push_this:
    // Object receivers need no strict-mode test or boxing in either mode.
    ldp x1, x2, [JS_ASM_REG_STATE, #JS_ASM_THIS_OBJECT]
    cmn x2, #1
    b.eq 3f
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_strict_this
    ldp x1, x2, [JS_ASM_REG_STATE, #JS_ASM_THIS_OBJECT]
    cbnz w0, 3f
    sub x9, x2, #2
    cmp x9, #1
    b.ls 2f
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_to_object
    cmp x1, #6
    b.eq Lexception
    b 4f
2:
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_global_object
    b 5f
3:
    mov x0, x1
    mov x1, x2
5:
    tbz x1, #63, 4f
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
4:
    stp x0, x1, [JS_ASM_REG_SP], #16
    NEXT

Lcontrol_special_object:
    ldrb w9, [JS_ASM_REG_PC], #1
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    cbz w9, 1f
    cmp w9, #1
    b.eq 2f
    cmp w9, #2
    b.eq 3f
    cmp w9, #3
    b.eq 4f
    cmp w9, #4
    b.eq 5f
    cmp w9, #5
    b.eq 6f
    cmp w9, #6
    b.eq 7f
    CALL_C js_asm_control_bad_special
1:
    CALL_C js_asm_control_arguments
    b 9f
2:
    CALL_C js_asm_control_mapped_arguments
    b 9f
3:
    CALL_C js_asm_control_current_function
    ldp x0, x1, [x0]
    b 8f
4:
    ldp x0, x1, [JS_ASM_REG_STATE, #JS_ASM_NEW_TARGET]
    b 8f
5:
    CALL_C js_asm_control_home_object
    b 8f
6:
    CALL_C js_asm_control_null_proto
    b 9f
7:
    CALL_C js_asm_control_import_meta
    b 9f
8:
    tbz x1, #63, 9f
    ldur w9, [x0, #-4]
    add w9, w9, #1
    stur w9, [x0, #-4]
9:
    stp x0, x1, [JS_ASM_REG_SP], #16
    cmp x1, #6
    b.eq Lexception
    NEXT

Lcontrol_rest:
    ldrh w9, [JS_ASM_REG_PC], #2
    ldr w1, [JS_ASM_REG_STATE, #JS_ASM_ARGC]
    ldr x2, [JS_ASM_REG_STATE, #JS_ASM_ARGV]
    cmp w9, w1
    csel w9, w9, w1, lo
    sub w1, w1, w9
    add x2, x2, x9, lsl #4
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_rest
    stp x0, x1, [JS_ASM_REG_SP], #16
    cmp x1, #6
    b.eq Lexception
    NEXT

Lcontrol_call:
    ldrh w5, [JS_ASM_REG_PC], #2
    sub x6, JS_ASM_REG_SP, x5, lsl #4
    stp x5, x6, [JS_ASM_REG_STATE, #JS_ASM_SCRATCH]
    ldp x1, x2, [x6, #-16]
    mov x3, #0
    mov x4, #3
    cmn x2, #1
    b.ne Ljs_slow_call
    ldrh w9, [x1, #JS_ASM_OBJECT_CLASS]
    cmp w9, #JS_ASM_CLASS_BYTECODE
    b.ne Ljs_slow_call
    adr x16, Ljs_slow_call
    bl Ljs_call_enter
Ljs_resume_call:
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
Ljs_slow_call:
    mov w3, w5
    mov x4, x6
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_call
    b Ljs_resume_call


Lcontrol_tail_call:
    ldrh w5, [JS_ASM_REG_PC], #2
    sub x6, JS_ASM_REG_SP, x5, lsl #4
    stp x5, x6, [JS_ASM_REG_STATE, #JS_ASM_SCRATCH]
    ldp x1, x2, [x6, #-16]
    mov x3, #0
    mov x4, #3
    cmn x2, #1
    b.ne Ljs_slow_tail_call
    ldrh w9, [x1, #JS_ASM_OBJECT_CLASS]
    cmp w9, #JS_ASM_CLASS_BYTECODE
    b.ne Ljs_slow_tail_call
    adr x16, Ljs_slow_tail_call
    bl Ljs_call_enter
Ljs_resume_tail_call:
    cmp x1, #6
    b.eq Lexception
    stp x0, x1, [JS_ASM_REG_STATE, #JS_ASM_RESULT]
    mov w0, #JS_ASM_DONE
    b Lexit
Ljs_slow_tail_call:
    mov w3, w5
    mov x4, x6
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_call
    b Ljs_resume_tail_call


Lcontrol_call_method:
    ldrh w5, [JS_ASM_REG_PC], #2
    sub x6, JS_ASM_REG_SP, x5, lsl #4
    stp x5, x6, [JS_ASM_REG_STATE, #JS_ASM_SCRATCH]
    ldp x1, x2, [x6, #-16]
    ldp x3, x4, [x6, #-32]
    cmn x2, #1
    b.ne Ljs_slow_call_method
    ldrh w9, [x1, #JS_ASM_OBJECT_CLASS]
    cmp w9, #JS_ASM_CLASS_BYTECODE
    b.ne Ljs_slow_call_method
    adr x16, Ljs_slow_call_method
    bl Ljs_call_enter
Ljs_resume_call_method:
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
Ljs_slow_call_method:
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_call_method
    b Ljs_resume_call_method


Lcontrol_tail_call_method:
    ldrh w5, [JS_ASM_REG_PC], #2
    sub x6, JS_ASM_REG_SP, x5, lsl #4
    stp x5, x6, [JS_ASM_REG_STATE, #JS_ASM_SCRATCH]
    ldp x1, x2, [x6, #-16]
    ldp x3, x4, [x6, #-32]
    cmn x2, #1
    b.ne Ljs_slow_tail_call_method
    ldrh w9, [x1, #JS_ASM_OBJECT_CLASS]
    cmp w9, #JS_ASM_CLASS_BYTECODE
    b.ne Ljs_slow_tail_call_method
    adr x16, Ljs_slow_tail_call_method
    bl Ljs_call_enter
Ljs_resume_tail_call_method:
    cmp x1, #6
    b.eq Lexception
    stp x0, x1, [JS_ASM_REG_STATE, #JS_ASM_RESULT]
    mov w0, #JS_ASM_DONE
    b Lexit
Ljs_slow_tail_call_method:
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_call_method
    b Ljs_resume_tail_call_method


HIDDEN js_asm_prepare_base_constructor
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

Lcontrol_call0:
    mov w5, #0
    sub x6, JS_ASM_REG_SP, x5, lsl #4
    stp x5, x6, [JS_ASM_REG_STATE, #JS_ASM_SCRATCH]
    ldp x1, x2, [x6, #-16]
    mov x3, #0
    mov x4, #3
    cmn x2, #1
    b.ne Ljs_slow_call0
    ldrh w9, [x1, #JS_ASM_OBJECT_CLASS]
    cmp w9, #JS_ASM_CLASS_BYTECODE
    b.ne Ljs_slow_call0
    adr x16, Ljs_slow_call0
    bl Ljs_call_enter
Ljs_resume_call0:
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
Ljs_slow_call0:
    mov w3, w5
    mov x4, x6
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_call
    b Ljs_resume_call0


Lcontrol_call1:
    mov w5, #1
    sub x6, JS_ASM_REG_SP, x5, lsl #4
    stp x5, x6, [JS_ASM_REG_STATE, #JS_ASM_SCRATCH]
    ldp x1, x2, [x6, #-16]
    mov x3, #0
    mov x4, #3
    cmn x2, #1
    b.ne Ljs_slow_call1
    ldrh w9, [x1, #JS_ASM_OBJECT_CLASS]
    cmp w9, #JS_ASM_CLASS_BYTECODE
    b.ne Ljs_slow_call1
    adr x16, Ljs_slow_call1
    bl Ljs_call_enter
Ljs_resume_call1:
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
Ljs_slow_call1:
    mov w3, w5
    mov x4, x6
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_call
    b Ljs_resume_call1


Lcontrol_call2:
    mov w5, #2
    sub x6, JS_ASM_REG_SP, x5, lsl #4
    stp x5, x6, [JS_ASM_REG_STATE, #JS_ASM_SCRATCH]
    ldp x1, x2, [x6, #-16]
    mov x3, #0
    mov x4, #3
    cmn x2, #1
    b.ne Ljs_slow_call2
    ldrh w9, [x1, #JS_ASM_OBJECT_CLASS]
    cmp w9, #JS_ASM_CLASS_BYTECODE
    b.ne Ljs_slow_call2
    adr x16, Ljs_slow_call2
    bl Ljs_call_enter
Ljs_resume_call2:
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
Ljs_slow_call2:
    mov w3, w5
    mov x4, x6
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_call
    b Ljs_resume_call2


Lcontrol_call3:
    mov w5, #3
    sub x6, JS_ASM_REG_SP, x5, lsl #4
    stp x5, x6, [JS_ASM_REG_STATE, #JS_ASM_SCRATCH]
    ldp x1, x2, [x6, #-16]
    mov x3, #0
    mov x4, #3
    cmn x2, #1
    b.ne Ljs_slow_call3
    ldrh w9, [x1, #JS_ASM_OBJECT_CLASS]
    cmp w9, #JS_ASM_CLASS_BYTECODE
    b.ne Ljs_slow_call3
    adr x16, Ljs_slow_call3
    bl Ljs_call_enter
Ljs_resume_call3:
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
Ljs_slow_call3:
    mov w3, w5
    mov x4, x6
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_call
    b Ljs_resume_call3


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

Lcontrol_check_ctor_return:
    ldur x9, [JS_ASM_REG_SP, #-8]
    cmn x9, #1
    b.eq 1f
    cmp x9, #3
    b.ne 2f
    mov x0, #1
    b 3f
    1:
    mov x0, #0
    3:
    mov x1, #1
    stp x0, x1, [JS_ASM_REG_SP], #16
    NEXT
    2:
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_ctor_return_error
    b Lexception

Lcontrol_check_ctor:
    ldr x9, [JS_ASM_REG_STATE, #JS_ASM_NEW_TARGET + 8]
    cmp x9, #3
    b.ne 1f
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_not_ctor
    b Lexception
    1:
    NEXT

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

Lcontrol_check_brand:
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_check_brand
    cmp w0, #0
    b.lt Lexception
    b.gt 1f
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_brand_error
    b Lexception
1:
    NEXT

Lcontrol_add_brand:
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_add_brand
    cbnz w0, Lexception
    mov x0, JS_ASM_REG_STATE
    sub x1, JS_ASM_REG_SP, #32
    mov w2, #2
    RELEASE_RANGE
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #32
    NEXT

Lcontrol_throw:
    ldp x1, x2, [JS_ASM_REG_SP, #-16]!
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_throw
    b Lexception

Lcontrol_throw_error:
    ldr w1, [JS_ASM_REG_PC], #4
    ldrb w2, [JS_ASM_REG_PC], #1
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    cbz w2, 1f
    cmp w2, #1
    b.eq 2f
    cmp w2, #2
    b.eq 3f
    cmp w2, #3
    b.eq 4f
    cmp w2, #4
    b.eq 5f
    cmp w2, #5
    b.eq 6f
    mov w1, w2
    CALL_C js_asm_control_error_kind
    b Lexception
1:
    CALL_C js_asm_control_error_readonly
    b Lexception
2:
    CALL_C js_asm_control_error_redeclare
    b Lexception
3:
    CALL_C js_asm_control_error_uninitialized
    b Lexception
4:
    CALL_C js_asm_control_error_super
    b Lexception
5:
    CALL_C js_asm_control_error_iterator
    b Lexception
6:
    CALL_C js_asm_control_error_assignment
    b Lexception

Lcontrol_regexp:
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_regexp
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    stp x0, x1, [JS_ASM_REG_SP, #-16]
    cmp x1, #6
    b.eq Lexception
    NEXT

Lcontrol_get_super:
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_super
    cmp x1, #6
    b.eq Lexception
    stp x0, x1, [JS_ASM_REG_STATE, #(JS_ASM_SCRATCH + 16)]
    mov x0, JS_ASM_REG_STATE
    sub x1, JS_ASM_REG_SP, #16
    mov w2, #1
    RELEASE_RANGE
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    ldp x0, x1, [JS_ASM_REG_STATE, #(JS_ASM_SCRATCH + 16)]
    stp x0, x1, [JS_ASM_REG_SP], #16
    NEXT

Lcontrol_import:
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_import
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

Lcontrol_return_async:
    mov x9, #0
    mov x10, #3
    stp x9, x10, [JS_ASM_REG_STATE, #JS_ASM_RESULT]
    mov w0, #JS_ASM_GENERATOR
    b Lexit

Lcontrol_initial_yield:
    mov x9, #3
    mov x10, #0
    stp x9, x10, [JS_ASM_REG_STATE, #JS_ASM_RESULT]
    mov w0, #JS_ASM_GENERATOR
    b Lexit

Lcontrol_yield:
    mov x9, #1
    mov x10, #0
    stp x9, x10, [JS_ASM_REG_STATE, #JS_ASM_RESULT]
    mov w0, #JS_ASM_GENERATOR
    b Lexit

Lcontrol_yield_star:
    mov x9, #2
    mov x10, #0
    stp x9, x10, [JS_ASM_REG_STATE, #JS_ASM_RESULT]
    mov w0, #JS_ASM_GENERATOR
    b Lexit

Lcontrol_async_yield_star:
    mov x9, #2
    mov x10, #0
    stp x9, x10, [JS_ASM_REG_STATE, #JS_ASM_RESULT]
    mov w0, #JS_ASM_GENERATOR
    b Lexit

Lcontrol_await:
    mov x9, #0
    mov x10, #0
    stp x9, x10, [JS_ASM_REG_STATE, #JS_ASM_RESULT]
    mov w0, #JS_ASM_GENERATOR
    b Lexit

Lcontrol_using_dispose_init:
    mov x0, #0
    mov x1, #4
    stp x0, x1, [JS_ASM_REG_SP], #16
    NEXT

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

Lcontrol_using_check:
    ldrb w1, [JS_ASM_REG_PC], #1
    ldp x2, x3, [JS_ASM_REG_SP, #-16]
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_control_using_method
    cmp x1, #6
    b.eq Lexception
    stp x0, x1, [JS_ASM_REG_SP], #16
    NEXT
