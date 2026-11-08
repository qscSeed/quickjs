/* TEST ONLY: portable model of the assembly continuation protocol.
   Passing this model does NOT validate the AArch64 machine code. */
static const uint8_t js_asm_sizes[256] = {
#define DEF(id, size, n_pop, n_push, f) [OP_ ## id] = size,
#define def(id, size, n_pop, n_push, f)
#include "../quickjs-opcode.h"
};

int js_asm_run(JSAsmState *s, int action)
{
    unsigned opcode;
    const uint8_t *operand;
    int res, take;
    for (;;) {
        if (action == JS_ASM_REBASE) {
            s->pc = s->b->byte_code_buf + s->jump_offset;
        } else if (action == JS_ASM_DONE || action == JS_ASM_GENERATOR) {
            s->pc += s->cursor_delta;
            return action;
        }
        opcode = *s->pc++;
        operand = s->pc;
#ifdef CONFIG_ASM_TRACE
        js_asm_trace_hit(opcode);
#endif
        action = JS_ASM_NEXT;
        switch (opcode) {
        case OP_goto:
            s->pc += (int32_t)get_u32(operand);
            goto poll;
        case OP_goto16:
            s->pc += get_i16(operand);
            goto poll;
        case OP_goto8:
            s->pc += get_i8(operand);
            goto poll;
        case OP_if_false: case OP_if_true:
        case OP_if_false8: case OP_if_true8:
            res = js_asm_to_bool(s);
            take = (opcode == OP_if_true || opcode == OP_if_true8) ? res : !res;
            if (opcode == OP_if_false8 || opcode == OP_if_true8)
                s->pc += take ? get_i8(operand) : 1;
            else
                s->pc += take ? (int32_t)get_u32(operand) : 4;
        poll:
            if (--s->b->realm->interrupt_counter <= 0)
                action = js_asm_poll(s);
            break;
        case OP_catch:
            *s->sp++ = JS_NewCatchOffset(s->b->realm,
                operand + (int32_t)get_u32(operand) - s->b->byte_code_buf);
            s->pc += 4;
            break;
        case OP_gosub:
            *s->sp++ = JS_NewInt32(s->b->realm, operand + 4 - s->b->byte_code_buf);
            s->pc += (int32_t)get_u32(operand);
            break;
        case OP_ret:
            if (JS_VALUE_GET_TAG(s->sp[-1]) != JS_TAG_INT ||
                (uint32_t)JS_VALUE_GET_INT(s->sp[-1]) >= s->b->byte_code_len) {
                action = js_asm_bad_ret(s);
            } else {
                s->pc = s->b->byte_code_buf + (uint32_t)JS_VALUE_GET_INT(*--s->sp);
            }
            break;
        default:
            action = js_asm_step(s, opcode);
            if (action == JS_ASM_NEXT)
                s->pc += js_asm_sizes[opcode] - 1;
            else if (action == JS_ASM_WITH)
                s->pc += 4 + (int32_t)get_u32(operand + 4);
            break;
        }
    }
}
