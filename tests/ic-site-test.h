/* Test-only discovery from actual compiler output. Production uses the encoded
 * slot operand and immutable kinds; it carries no PC-to-slot directory. */
#ifndef IC_SITE_TEST_H
#define IC_SITE_TEST_H
static uint32_t __maybe_unused ic_site_pc(JSFunctionBytecode *b, uint32_t index)
{
    for (uint32_t pc = 0; pc < (uint32_t)b->byte_code_len;) {
        unsigned op = b->byte_code_buf[pc];
        if (op >= OP_COUNT)
            return UINT32_MAX;
        unsigned length = short_opcode_info(op).size;
        if (length > (uint32_t)b->byte_code_len - pc)
            return UINT32_MAX;
        if (js_ic_opcode_kind(op) != JS_IC_NONE &&
            get_u32(b->byte_code_buf + pc + length - 4) == index)
            return pc;
        pc += length;
    }
    return UINT32_MAX;
}
#endif
