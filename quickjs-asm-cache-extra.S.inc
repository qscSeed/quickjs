#ifdef JS_ASM_TOS_CACHE
/* Existing dense element replacement consumes the register-owned value.
 * Append/conversion/exotic cases materialize it and retain the normal path.
 * Keep the old value's release before the receiver's release, as in C. */
Lcache_put_array_el:
    ldp x5, x6, [JS_ASM_REG_SP, #-48]
    ldp x3, x4, [JS_ASM_REG_SP, #-32]
    cmn x6, #1
    b.ne Lcache_put_array_generic
    cbnz x4, Lcache_put_array_generic
    ldrh w9, [x5, #JS_ASM_OBJECT_CLASS]
    cmp w9, #JS_ASM_CLASS_ARRAY
    b.ne Lcache_put_array_generic
    ldr w9, [x5, #JS_ASM_ARRAY_COUNT]
    cmp w3, w9
    b.lo Lcache_put_array_existing
    b.ne Lcache_put_array_generic
    // Reuse the original append guards without repeating class/index loads.
    stp x0, x1, [JS_ASM_REG_SP, #-16]
    mov x9, x5
    b Lprop_put_array_el_append
Lcache_put_array_existing:
    ldr x9, [x5, #JS_ASM_ARRAY_VALUES]
    add x9, x9, w3, uxtw #4
    ldp x3, x4, [x9]
    stp x0, x1, [x9]
    tbz x4, #63, Lcache_put_array_receiver
    ldur w9, [x3, #-4]
    subs w9, w9, #1
    stur w9, [x3, #-4]
    b.gt Lcache_put_array_receiver
    // A destructor invalidates caller-saved registers. Materialize first,
    // then reuse the normal receiver cleanup with its fully visible operands.
    stp x0, x1, [JS_ASM_REG_SP, #-16]
    mov x1, x3
    mov x2, x4
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_destroy_value
    b Lprop_put_array_el_release
Lcache_put_array_receiver:
    // No C call has occurred, so x0/x1 still hold the transferred value and
    // x5 the borrowed receiver. Only actual destruction needs a stack spill.
    ldur w9, [x5, #-4]
    subs w9, w9, #1
    stur w9, [x5, #-4]
    b.gt Lcache_put_array_done
    stp x0, x1, [JS_ASM_REG_SP, #-16]
    mov x1, x5
    mov x2, #-1
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_destroy_value
Lcache_put_array_done:
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #48
    NEXT
Lcache_put_array_generic:
    // Generic semantics receive the already decoded operands. Preserve the
    // register-owned value before converting them to the C service's ABI.
    stp x0, x1, [JS_ASM_REG_SP, #-16]
    mov x7, x1
    mov x1, x5
    mov x2, x6
    mov x5, x0
    mov x6, x7
    b Lprop_put_array_el_call
#endif
