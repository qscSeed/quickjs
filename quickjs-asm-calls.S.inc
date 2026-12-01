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
HIDDEN js_asm_constructor_poll
HIDDEN js_asm_constructor_overflow
Ljs_call_enter:
    mov x0, x30
    mov x7, x16
    b C_SYMBOL(qjs_bc_resume_native_frame_enter_call)

/* Getter callers own their retained callee outside the operand range. Cold
 * poll/overflow exits return an exception to the getter's cleanup continuation. */
Ljs_getter_enter:
    mov x0, x30
    mov x7, x16
    b C_SYMBOL(qjs_bc_resume_native_frame_enter_getter)

/* All exits from an assembly-owned ordinary child converge here, including
 * uncaught exceptions. Captured slots close before locals are released. */
Ljs_call_return:
    b C_SYMBOL(qjs_bc_resume_native_frame_return_start)
