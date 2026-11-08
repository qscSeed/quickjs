/* QuickJS assembly interpreter internal ABI, version 1. MIT license. */
#ifndef QUICKJS_ASM_H
#define QUICKJS_ASM_H
#include "quickjs-asm-layout.h"

/* Value tags of this checkout; checked against quickjs.h in the runtime. */
#define JS_ASM_TAG_BIG_INT     (-9)
#define JS_ASM_TAG_SYMBOL      (-8)
#define JS_ASM_TAG_STRING      (-7)
#define JS_ASM_TAG_STRING_ROPE (-6)

/* Keep the fixed prefix synchronized with the static assertions in the bridge. */
#define JS_ASM_PC               0
#define JS_ASM_SP               8
#define JS_ASM_CTX             16
#define JS_ASM_BYTE_CODE       24
#define JS_ASM_VAR_BUF         32
#define JS_ASM_ARG_BUF         40
#define JS_ASM_CPOOL           48
#define JS_ASM_BYTE_CODE_LEN   56
#define JS_ASM_JUMP_OFFSET     64
#define JS_ASM_RESULT          72
#define JS_ASM_INTERRUPT       88
#define JS_ASM_CURSOR_DELTA    96
#define JS_ASM_FUNC_OBJECT    144
#define JS_ASM_THIS_OBJECT    160
#define JS_ASM_NEW_TARGET     176
#define JS_ASM_ARGC           192
#define JS_ASM_ARGV           200

#define JS_ASM_NEXT       0
#define JS_ASM_DONE       1
#define JS_ASM_GENERATOR  2
#define JS_ASM_REBASE     3
#define JS_ASM_WITH       4

#ifndef __ASSEMBLER__
/* Fixed offsets above are public to this internal ABI; other fields are private. */
typedef struct JSAsmState {
    const uint8_t *pc;
    JSValue *sp;
    JSContext *ctx;
    const uint8_t *byte_code;
    JSValue *var_buf;
    JSValue *arg_buf;
    JSValue *cpool;
    uint64_t byte_code_len;
    int64_t jump_offset;
    JSValue result;
    int *interrupt_counter;
    int64_t cursor_delta;
    JSContext *caller_ctx;
    JSRuntime *rt;
    JSFunctionBytecode *b;
    JSStackFrame *sf;
    JSVarRef **var_refs;
    JSValue func_obj;
    JSValue this_obj;
    JSValue new_target;
    int argc;
    JSValue *argv;
    JSValue *stack_buf;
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
