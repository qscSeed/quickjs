/* Final bytecode output. Peephole rules emit ordinary opcode/operand bytes;
 * this writer appends the registry-declared feedback operand exactly when an
 * instruction completes. Labels and source PCs therefore use final positions
 * from the start, without a second bytecode buffer or a PC relocation map. */
typedef struct JSBytecodeWriter {
    DynBuf *out;
    uint32_t feedback_count;
    uint8_t remaining;
    uint8_t feedback;
} JSBytecodeWriter;

static inline void js_bc_finish(JSBytecodeWriter *w)
{
    if (!w->remaining && w->feedback) {
        dbuf_put_u32(w->out, w->feedback_count++);
        w->feedback = FALSE;
    }
}

static inline void js_bc_putc(JSBytecodeWriter *w, uint8_t byte)
{
    if (dbuf_error(w->out))
        return;
    if (!w->remaining) {
        assert(byte < OP_COUNT);
        w->remaining = legacy_short_opcode_info(byte).size - 1;
        w->feedback = js_ic_opcode_kind(byte) != JS_IC_NONE;
    } else {
        w->remaining--;
    }
    dbuf_putc(w->out, byte);
    js_bc_finish(w);
}

static inline void js_bc_put_u16(JSBytecodeWriter *w, uint16_t value)
{
    if (dbuf_error(w->out))
        return;
    assert(w->remaining >= 2);
    dbuf_put_u16(w->out, value);
    w->remaining -= 2;
    js_bc_finish(w);
}

static inline void js_bc_put_u32(JSBytecodeWriter *w, uint32_t value)
{
    if (dbuf_error(w->out))
        return;
    assert(w->remaining >= 4);
    dbuf_put_u32(w->out, value);
    w->remaining -= 4;
    js_bc_finish(w);
}

static void js_bc_put(JSBytecodeWriter *w, const uint8_t *bytes, size_t length)
{
    while (length && !dbuf_error(w->out)) {
        size_t count;
        if (w->remaining) {
            count = length < w->remaining ? length : w->remaining;
            dbuf_put(w->out, bytes, count);
            w->remaining -= count;
            js_bc_finish(w);
        } else {
            int op = bytes[0];
            assert(op < OP_COUNT);
            count = legacy_short_opcode_info(op).size;
            if (length < count) {
                js_bc_putc(w, op);
                count = 1;
            } else {
                dbuf_put(w->out, bytes, count);
                if (js_ic_opcode_kind(op) != JS_IC_NONE)
                    dbuf_put_u32(w->out, w->feedback_count++);
            }
        }
        bytes += count;
        length -= count;
    }
}
