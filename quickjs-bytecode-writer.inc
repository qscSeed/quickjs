/* Final bytecode output. Peephole rules emit ordinary opcode/operand bytes;
 * this writer appends the registry-declared feedback operand exactly when an
 * instruction completes. Labels and source PCs therefore use final positions
 * from the start, without a second bytecode buffer or a PC relocation map. */
typedef struct JSBytecodeWriter {
    DynBuf *out;
    DynBuf *metadata;
    uint32_t feedback_count;
    uint8_t remaining;
    uint8_t feedback; /* pending JSICKind, or JS_IC_NONE */
} JSBytecodeWriter;

static inline void js_bc_feedback(JSBytecodeWriter *w, JSICKind kind)
{
    uint32_t index = w->feedback_count;
    uint8_t bits = kind - JS_IC_LOAD_NAMED;
    assert(w->metadata && kind >= JS_IC_LOAD_NAMED && kind <= JS_IC_STORE_KEYED);
    if (dbuf_error(w->out))
        return;
    if (!(index % 4)) {
        dbuf_putc(w->metadata, bits);
    } else if (!dbuf_error(w->metadata)) {
        w->metadata->buf[index / 4] |= bits << (2 * (index % 4));
    }
    if (dbuf_error(w->metadata)) {
        dbuf_set_error(w->out);
        return;
    }
    dbuf_put_u32(w->out, index);
    if (!dbuf_error(w->out))
        w->feedback_count++;
}

static inline void js_bc_finish(JSBytecodeWriter *w)
{
    if (!w->remaining && w->feedback) {
        js_bc_feedback(w, w->feedback);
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
        w->feedback = js_ic_opcode_kind(byte);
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
                    js_bc_feedback(w, js_ic_opcode_kind(op));
            }
        }
        bytes += count;
        length -= count;
    }
}
