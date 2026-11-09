/* QuickJS assembly interpreter internal ABI, contract version 3. MIT license. */
#ifndef QUICKJS_ASM_H
#define QUICKJS_ASM_H
#include "quickjs-asm-layout.h"

#ifndef __ASSEMBLER__
/* Fixed offsets above are public to this internal ABI; other fields are private. */
typedef struct JSAsmState {
    const uint8_t *pc;
    JSValue *sp;
    int64_t jump_offset;
    JSValue result;
    int64_t cursor_delta;
    JSContext *caller_ctx;
    JSFunctionBytecode *b;
    JSStackFrame *sf;
    JSVarRef **var_refs;
    JSValue this_obj;
    JSValue new_target;
    int argc;
    JSValue *argv;
    JSValue *stack_buf;
    /* NULL at a C entry; otherwise an assembly-owned child frame. */
    struct JSAsmState *parent;
    /* Two VM scratch cells; independent of native SP and C callee saves. */
    uint64_t scratch[4];
} JSAsmState;

int js_asm_run(JSAsmState *s, int action);
#ifdef CONFIG_ASM_INTERPRETER_TEST
int js_asm_step(JSAsmState *s, unsigned opcode);
#endif
int js_asm_poll(JSAsmState *s);
int js_asm_to_bool(JSAsmState *s);
int js_asm_bad_ret(JSAsmState *s);
#endif
#endif
