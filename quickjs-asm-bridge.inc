/* C boundary for the assembly-owned interpreter. MIT license. */
#include "quickjs-asm.h"
#include "quickjs-asm-layout.inc"
#if defined(CONFIG_ASM_AARCH64) && defined(CONFIG_ASM_INTERPRETER_TEST)
#error Assembly backend and test model are mutually exclusive
#endif

#if defined(CONFIG_ASM_AARCH64) && !defined(__aarch64__)
#error CONFIG_ASM_AARCH64 requires an AArch64 compiler
#endif
#if defined(JS_NAN_BOXING) || defined(__AARCH64EB__)
#error The assembly interpreter requires little-endian 64-bit JSValue layout
#endif
_Static_assert(sizeof(void *) == 8 && sizeof(JSValue) == 16, "assembly ABI layout");
_Static_assert(offsetof(JSValue, tag) == 8, "assembly JSValue tag offset");
#define CHECK_OFFSET(field, name) \
    _Static_assert(offsetof(JSAsmState, field) == JS_ASM_ ## name, "assembly state " #field)
CHECK_OFFSET(pc, PC);
CHECK_OFFSET(sp, SP);
CHECK_OFFSET(ctx, CTX);
CHECK_OFFSET(byte_code, BYTE_CODE);
CHECK_OFFSET(var_buf, VAR_BUF);
CHECK_OFFSET(arg_buf, ARG_BUF);
CHECK_OFFSET(cpool, CPOOL);
CHECK_OFFSET(byte_code_len, BYTE_CODE_LEN);
CHECK_OFFSET(jump_offset, JUMP_OFFSET);
CHECK_OFFSET(result, RESULT);
CHECK_OFFSET(interrupt_counter, INTERRUPT);
CHECK_OFFSET(cursor_delta, CURSOR_DELTA);
CHECK_OFFSET(new_target, NEW_TARGET);
CHECK_OFFSET(this_obj, THIS_OBJECT);
CHECK_OFFSET(func_obj, FUNC_OBJECT);
CHECK_OFFSET(argc, ARGC);
CHECK_OFFSET(argv, ARGV);
#undef CHECK_OFFSET
_Static_assert(JS_TAG_INT == 0 && JS_TAG_BOOL == 1 && JS_TAG_NULL == 2 &&
               JS_TAG_UNDEFINED == 3 && JS_TAG_CATCH_OFFSET == 5 &&
               JS_TAG_SHORT_BIG_INT == 7, "assembly value tags");

#ifdef CONFIG_ASM_TRACE
static uint64_t js_asm_counts[256];
static const char *const js_asm_names[256] = {
#define DEF(id, size, pop, push, f) [OP_ ## id] = #id,
#define def(id, size, pop, push, f)
#include "quickjs-opcode.h"
};
void js_asm_trace_hit(unsigned opcode)
{
    __atomic_fetch_add(&js_asm_counts[opcode], 1, __ATOMIC_RELAXED);
}
static void __attribute__((destructor)) js_asm_trace_dump(void)
{
    const char *path = getenv("QJS_ASM_TRACE_FILE");
    FILE *f;
    unsigned i;
    if (!path || !(f = fopen(path, "a")))
        return;
    for (i = 0; i < 256; i++) {
        uint64_t count = __atomic_load_n(&js_asm_counts[i], __ATOMIC_RELAXED);
        if (count)
            fprintf(f, "%s %u %s %" PRIu64 "\n",
#ifdef CONFIG_ASM_INTERPRETER_TEST
                    "reference",
#else
                    "aarch64",
#endif
                    i, js_asm_names[i] ? js_asm_names[i] : "out_of_range", count);
    }
    fclose(f);
}
#endif

/* Never assigns s->pc: assembly alone commits branch and resume targets. */
static int js_asm_exception(JSAsmState *s, const uint8_t *cursor)
{
    JSContext *ctx = s->ctx;
    JSRuntime *rt = s->rt;
    JSValue *sp = s->sp;
    if (is_backtrace_needed(ctx, rt->current_exception)) {
        s->sf->cur_pc = cursor;
        build_backtrace(ctx, rt->current_exception, NULL, 0, 0, 0);
    }
    if (!rt->current_exception_is_uncatchable) {
        while (sp > s->stack_buf) {
            JSValue val = *--sp;
            JS_FreeValue(ctx, val);
            if (JS_VALUE_GET_TAG(val) == JS_TAG_CATCH_OFFSET) {
                int pos = JS_VALUE_GET_INT(val);
                if (pos == 0) {
                    JS_FreeValue(ctx, sp[-1]);
                    sp--;
                    JS_IteratorClose(ctx, sp[-1], TRUE);
                } else {
                    *sp++ = rt->current_exception;
                    rt->current_exception = JS_UNINITIALIZED;
                    s->sp = sp;
                    s->jump_offset = pos;
                    return JS_ASM_REBASE;
                }
            }
        }
    }
    s->sp = sp;
    s->result = JS_EXCEPTION;
    s->cursor_delta = cursor - s->pc;
    return s->b->func_kind == JS_FUNC_NORMAL ? JS_ASM_DONE : JS_ASM_GENERATOR;
}

/* Called only when assembly's decrement reaches the interrupt threshold. */
int js_asm_poll(JSAsmState *s)
{
    if (__js_poll_interrupts(s->ctx))
        return js_asm_exception(s, s->pc);
    return JS_ASM_NEXT;
}

/* Host oracle only. Production ASM owns operand consumption and releases. */
#ifdef CONFIG_ASM_INTERPRETER_TEST
int js_asm_to_bool(JSAsmState *s)
{
    return JS_ToBoolFree(s->ctx, *--s->sp);
}
#endif

int js_asm_bad_ret(JSAsmState *s)
{
    JS_ThrowInternalError(s->ctx, "invalid ret value");
    return js_asm_exception(s, s->pc);
}

int js_asm_raise_exception(JSAsmState *s)
{
    return js_asm_exception(s, s->pc);
}
void js_asm_free_value(JSAsmState *s, JSValue value)
{
    JS_FreeValue(s->ctx, value);
}
void js_asm_free_range(JSAsmState *s, JSValue *p, unsigned count)
{
    while (count--) JS_FreeValue(s->ctx, *p++);
}
JSValue *js_asm_get_var_ref_slot(JSAsmState *s, unsigned index)
{
    return s->var_refs[index]->pvalue;
}
#include "quickjs-asm-arithmetic-runtime.inc"
#include "quickjs-asm-properties-runtime.inc"
#include "quickjs-asm-bindings-runtime.inc"
#include "quickjs-asm-iterators-runtime.inc"
#include "quickjs-asm-control-runtime.inc"

/* Reference oracle ONLY. Never compiled into the AArch64 backend. */
#ifdef CONFIG_ASM_INTERPRETER_TEST
/* One opcode per call. This function cannot dispatch or execute a second one.
   pc is only a local operand/diagnostic cursor, never the VM's live PC. */
int js_asm_step(JSAsmState *s, unsigned opcode)
{
    JSContext *ctx = s->ctx, *caller_ctx = s->caller_ctx;
    JSRuntime *rt = s->rt;
    JSValue *stack_buf = s->stack_buf;
    JSValueConst func_obj = s->func_obj;
    JSFunctionBytecode *b = s->b;
    JSObject *p = JS_VALUE_GET_OBJ(s->sf->cur_func);
    JSStackFrame *sf = s->sf;
    const uint8_t *pc = s->pc;
    JSValue *sp = s->sp, *var_buf = s->var_buf, *arg_buf = s->arg_buf;
    JSValue ret_val, *call_argv;
    JSVarRef **var_refs = s->var_refs;
    JSValueConst this_obj = s->this_obj, new_target = s->new_target;
    int argc = s->argc, call_argc, i;
    JSValue *argv = s->argv;
    int asm_action = JS_ASM_NEXT;
#define JS_ASM_STEP 1
#define CASE(op) case op
#define DEFAULT default
#define BREAK goto asm_next
    switch (opcode) {
#include "quickjs-interpreter.inc"
    }
 asm_next:
    s->sp = sp;
    return asm_action;
 done:
    s->sp = sp;
    s->result = ret_val;
    s->cursor_delta = pc - s->pc;
    return JS_ASM_DONE;
 done_generator:
    s->sp = sp;
    s->result = ret_val;
    s->cursor_delta = pc - s->pc;
    return JS_ASM_GENERATOR;
 exception:
    s->sp = sp;
    return js_asm_exception(s, pc);
#undef JS_ASM_STEP
#undef CASE
#undef DEFAULT
#undef BREAK
}

#include "tests/quickjs-asm-reference.inc"
#endif
