/* Ordinary JS -> JS calls stay in this interpreter invocation. Each child owns
 * scratch space, JSAsmState, JSStackFrame and its variable-sized value area on
 * the native stack. x29 remains the root C unwind frame. No C prologue or C
 * call is needed to enter/return from an ordinary bytecode function.
 *
 * Entry: x1/x2 function, x3/x4 receiver, w5 argc, x6 argv;
 * x16 slow continuation, x30 result continuation from the internal BL.
 * Callers check the value/class before BL; all guards preserve x1-x6.
 * Non-bytecode callable classes and suspended function kinds use the existing
 * semantic C entry. Poll expiry/stack exhaustion call cold semantic helpers,
 * never JS_CallInternal. */
HIDDEN js_asm_call_close_refs
HIDDEN js_asm_call_stack_overflow
Ljs_call_enter:
    ldr x9, [x1, #JS_ASM_OBJECT_B]
    ldrb w10, [x9, #JS_ASM_B_FLAGS]
    tst w10, #0x30
    b.ne Ljs_call_slow
    // The original entry polls the caller context, before changing realms.
    ldr w10, [x28, #JS_ASM_CTX_INTERRUPT]
    cmp w10, #1
    b.le Ljs_call_poll
    sub w10, w10, #1
    str w10, [x28, #JS_ASM_CTX_INTERRUPT]
Ljs_call_checked:
    ldrh w10, [x9, #JS_ASM_B_ARG_COUNT]
    cmp w5, w10
    csel w10, w10, wzr, lo
    ldrh w11, [x9, #JS_ASM_B_VAR_COUNT]
    ldrh w12, [x9, #JS_ASM_B_STACK_SIZE]
    ldrh w13, [x9, #JS_ASM_B_REF_COUNT]
    add x14, x10, x11
    add x14, x14, x12
    lsl x14, x14, #4
    add x14, x14, x13, lsl #3
    add x14, x14, #(JS_ASM_CHILD_HEADER + 15)
    and x14, x14, #-16
    mov x15, sp
    sub x15, x15, x14
#ifdef JS_ASM_TOS_CACHE
    ldr x11, [x28, #JS_ASM_CTX_RT]
#else
    mov x11, x24
#endif
    ldr x11, [x11, #JS_ASM_RT_STACK_LIMIT]
    cmp x15, x11
    b.lo Ljs_call_overflow
    stp x20, x21, [x19, #JS_ASM_PC]
    ldr x11, [x19, #JS_ASM_STATE_SF]
    str x20, [x11, #48]
    mov x0, sp
    mov sp, x15
    stp x0, x30, [sp, #JS_ASM_CHILD_SAVED_SP]
    nop // retain the controlled entry layout
    mov x14, sp
    str x19, [x14, #JS_ASM_PARENT]
    stp x28, x9, [x14, #48]
    mov x19, x14
    nop
    add x15, sp, #JS_ASM_CHILD_SF
    str x11, [x15] // direct JS caller is the previous runtime frame
    stp x1, x2, [x15, #8]
    stp x3, x4, [x19, #JS_ASM_THIS_OBJECT]
    mov x0, #3
    stp xzr, x0, [x19, #JS_ASM_NEW_TARGET]
    stp x5, x6, [x19, #JS_ASM_ARGC]
    nop
    ldr x0, [x1, #JS_ASM_OBJECT_VAR_REFS]
    stp x15, x0, [x19, #JS_ASM_STATE_SF]
    add x12, sp, #JS_ASM_CHILD_HEADER
    mov x26, x6
    cbz w10, Ljs_args_ready
    mov x26, x12
    mov w0, #0
Ljs_copy_args:
    cmp w0, w5
    b.hs Ljs_fill_args
    ldp x1, x2, [x6]
    add x6, x6, #16
    stp x1, x2, [x12], #16
    tbz x2, #63, Ljs_copy_next
    ldur w11, [x1, #-4]
    add w11, w11, #1
    stur w11, [x1, #-4]
Ljs_copy_next:
    add w0, w0, #1
    b Ljs_copy_args
Ljs_fill_args:
    mov x2, #3
Ljs_fill_arg_loop:
    cmp w0, w10
    b.hs Ljs_args_ready
    stp xzr, x2, [x12], #16
    add w0, w0, #1
    b Ljs_fill_arg_loop
Ljs_args_ready:
    // x12 is the end of the optional copied argument area.
    mov x25, x12
    ldrh w11, [x9, #JS_ASM_B_VAR_COUNT]
    mov x2, #3
Ljs_init_vars:
    cbz w11, Ljs_vars_ready
    stp xzr, x2, [x12], #16
    sub w11, w11, #1
    b Ljs_init_vars
Ljs_vars_ready:
    mov x21, x12
    str x21, [x19, #JS_ASM_STATE_STACK_BUF]
    ldrh w11, [x9, #JS_ASM_B_STACK_SIZE]
    add x12, x12, x11, lsl #4
    mov x13, x12
    ldrh w11, [x9, #JS_ASM_B_REF_COUNT]
Ljs_init_refs:
    cbz w11, Ljs_refs_ready
    str xzr, [x12], #8
    sub w11, w11, #1
    b Ljs_init_refs
Ljs_refs_ready:
    // x15 still holds the child frame; its state pointer was paired with var_refs.
    nop
    nop
#ifdef JS_ASM_TOS_CACHE
    ldr x11, [x28, #JS_ASM_CTX_RT]
#else
    mov x11, x24
#endif
    stp x26, x25, [x15, #24]
    str x13, [x15, #40]
    ldr x20, [x9, #JS_ASM_B_CODE]
    cmp w10, #0
    csel w5, w10, w5, ne
    nop
    ldrb w12, [x9, #JS_ASM_B_MODE]
    stp w5, w12, [x15, #56]
    str x15, [x11, #JS_ASM_RT_CURRENT_FRAME]
    ldp x28, x27, [x9, #JS_ASM_B_REALM]
    nop
    // Child PC/SP stay in registers until a runtime boundary observes them.
    nop // preserve the measured handler layout
    NEXT
Ljs_call_slow:
    ret x16 // pop this internal BL before the rare nonordinary C entry
Ljs_call_poll:
    stp x20, x21, [x19, #JS_ASM_PC]
    ldr x10, [x19, #JS_ASM_STATE_SF]
    str x20, [x10, #48]
    stp x1, x2, [sp, #-80]!
    stp x3, x4, [sp, #16]
    stp x5, x6, [sp, #32]
    stp x16, x30, [sp, #48]
    str x9, [sp, #64]
    mov x0, x19
    CALL_C js_asm_poll
    ldp x1, x2, [sp]
    ldp x3, x4, [sp, #16]
    ldp x5, x6, [sp, #32]
    ldp x16, x30, [sp, #48]
    ldr x9, [sp, #64]
    add sp, sp, #80
    ldr x21, [x19, #JS_ASM_SP]
    cbnz w0, Ljs_call_abort
    b Ljs_call_checked
Ljs_call_overflow:
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x19
    CALL_C js_asm_call_stack_overflow
    ldr x21, [x19, #JS_ASM_SP]
Ljs_call_abort:
    adr x16, Laction
    ret x16 // no child exists; balance the pending internal BL on error

/* All exits from an assembly-owned ordinary child converge here, including
 * uncaught exceptions. Captured slots close before locals are released. */
Ljs_call_return:
    // Captured-slot closing does not read PC/SP; destruction publishes them.
    nop // preserve the measured handler layout
    ldr x9, [x19, #JS_ASM_STATE_B]
    ldrh w9, [x9, #JS_ASM_B_REF_COUNT]
    cbz w9, Ljs_release_locals
    mov x0, x19
    CALL_C js_asm_call_close_refs
Ljs_release_locals:
    // C-style tag-first loop: integer slots avoid a payload load and extra jump.
    add x10, sp, #JS_ASM_CHILD_HEADER
    b Ljs_clean_check
Ljs_clean_next:
    add x10, x10, #16
Ljs_clean_check:
    cmp x10, x21
    b.hs Ljs_locals_done
    ldr x2, [x10, #8]
    tbz x2, #63, Ljs_clean_next
    ldr x1, [x10]
    ldur w9, [x1, #-4]
    subs w9, w9, #1
    stur w9, [x1, #-4]
    b.gt Ljs_clean_next
    stp x10, x11, [sp, #-16]!
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x19
    CALL_C js_asm_destroy_value
    ldp x10, x11, [sp], #16
    b Ljs_clean_next
    // Fixed cold padding keeps every following handler at the measured address.
    .fill (192 - (. - Ljs_release_locals)) / 4, 4, 0xd503201f
Ljs_locals_done:
    // Child state and inline JSStackFrame have fixed offsets from native SP.
    // Reuse the already loaded parent frame and saved caller context.
    ldr x9, [sp, #JS_ASM_CHILD_SF]
#ifdef JS_ASM_TOS_CACHE
    ldr x10, [x28, #JS_ASM_CTX_RT]
#else
    mov x10, x24
#endif
    str x9, [x10, #JS_ASM_RT_CURRENT_FRAME]
    ldp x0, x1, [sp, #JS_ASM_RESULT]
    ldr x28, [sp, #48]
    ldr x19, [sp, #JS_ASM_PARENT]
    ldp x26, x25, [x9, #24]
    ldp x20, x21, [x19, #JS_ASM_PC]
    ldr x9, [x19, #JS_ASM_STATE_B]
    ldr x27, [x9, #JS_ASM_B_CPOOL]
    ldr x16, [sp, #JS_ASM_CHILD_SAVED_SP]
    ldr x17, [sp, #JS_ASM_CHILD_CONTINUE]
    mov sp, x16
    ret x17
    // Preserve all following instruction addresses for the counterfactual.
    nop
    nop
