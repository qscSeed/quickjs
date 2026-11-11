"""Existing native constructor frame entry, fallback and return ownership ABI."""

TEMPLATE = r'''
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

'''

def bridges(export):
    return (export('qjs_bc_invoke_fast_call_constructor')+
            '    stp x5, x6, [x19, #JS_ASM_SCRATCH]\n'+TEMPLATE+
            export('qjs_bc_invoke_slow_call_constructor')+
            '    stp x5, x6, [x19, #JS_ASM_SCRATCH]\n    b Lconstructor_generic\n')
