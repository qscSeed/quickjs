/* Resolve final branch widths in the same emission order as the original
 * shrinker. Keep positions in the uncompressed buffer until every decision
 * is made: a prefix sum translates targets using only earlier decisions.
 * Each retained byte is moved at most once, and metadata is translated once.
 * This avoids moving the tail and walking all metadata for every short jump. */
#if SHORT_OPCODES
static int js_bc_removed_before(const JumpSlot *jumps, int count, int pos)
{
    int lo = 0, hi = count;
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (jumps[mid].pos < pos)
            lo = mid + 1;
        else
            hi = mid;
    }
    return lo ? jumps[lo - 1].removed : 0;
}

static void js_bc_shrink(JSFunctionDef *s, DynBuf *out)
{
    int i, removed = 0;
    size_t read_pos = 0, write_pos = 0;

    for (i = 0; i < s->jump_count; i++) {
        JumpSlot *jp = &s->jump_slots[i];
        int target = s->label_slots[jp->label].addr;
        int pos = jp->pos - removed;
        int diff = target - js_bc_removed_before(s->jump_slots, i, target) - pos;
        int delta = jp->op == OP_goto16 ? 1 : 3;

        if (jp->op == OP_goto16 || jp->op == OP_if_false ||
            jp->op == OP_if_true || jp->op == OP_goto) {
            if (diff >= -128 && diff <= 127 + delta) {
                jp->size = 1;
                jp->op = jp->op == OP_goto16 ? OP_goto8 :
                         OP_if_false8 + (jp->op - OP_if_false);
                out->buf[jp->pos - 1] = jp->op;
                removed += delta;
            } else if (diff == (int16_t)diff && jp->op == OP_goto) {
                jp->size = 2;
                jp->op = OP_goto16;
                out->buf[jp->pos - 1] = jp->op;
                removed += 2;
            }
        }
        jp->removed = removed;
    }
    if (!removed)
        return;

    /* Labels include unresolved unused labels (-1); source entries can also
     * name the end of the buffer. Strictly-earlier operand positions match
     * the old shrinker's metadata-update condition in both cases. */
    for (i = 0; i < s->label_count; i++) {
        LabelSlot *ls = &s->label_slots[i];
        ls->addr -= js_bc_removed_before(s->jump_slots, s->jump_count, ls->addr);
    }
    for (i = 0; i < s->line_number_count; i++) {
        LineNumberSlot *line = &s->line_number_slots[i];
        line->pc -= js_bc_removed_before(s->jump_slots, s->jump_count, line->pc);
    }
    for (i = 0; i < s->jump_count; i++) {
        JumpSlot *jp = &s->jump_slots[i];
        int delta = jp->removed - (i ? s->jump_slots[i - 1].removed : 0);
        if (delta) {
            size_t keep_end = jp->pos + jp->size;
            size_t count = keep_end - read_pos;
            memmove(out->buf + write_pos, out->buf + read_pos, count);
            write_pos += count;
            read_pos = keep_end + delta;
        }
    }
    memmove(out->buf + write_pos, out->buf + read_pos, out->size - read_pos);
    out->size -= removed;

    for (i = 0; i < s->jump_count; i++) {
        JumpSlot *jp = &s->jump_slots[i];
        int diff;
        jp->pos -= i ? s->jump_slots[i - 1].removed : 0;
        diff = s->label_slots[jp->label].addr - jp->pos;
        switch (jp->size) {
        case 1:
            put_u8(out->buf + jp->pos, diff);
            break;
        case 2:
            put_u16(out->buf + jp->pos, diff);
            break;
        case 4:
            put_u32(out->buf + jp->pos, diff);
            break;
        }
    }
}
#endif
