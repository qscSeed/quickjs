/* QuickJS assembly interpreter internal ABI, contract version 7. MIT license. */
#ifndef QUICKJS_ASM_H
#define QUICKJS_ASM_H
/* Ordinary define_field descriptor specialization; keep a diagnostic control. */
#ifndef QJS_ASM_DEFINE_PLAIN
#define QJS_ASM_DEFINE_PLAIN 1
#endif
#include "quickjs-asm-layout.h"

#ifndef __ASSEMBLER__
/* Shared live frame prefix. js_asm_run copies the C entry/exit record to/from
 * VM-owned native-stack storage; handlers derive it from SP + temporary bytes. */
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
    /* Two VM scratch cells, part of the live prefix (not C callee saves). */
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
