/* Differential branch-compaction oracle: preserve the previous emission-order
 * width decisions, byte operands, labels and source PCs on mixed streams.
 * End-to-end parser, debug/ROM and serialization tests live in test_ic_bytecode.
 */
#include "../quickjs.c"
static unsigned checks;
#define CHECK(c) do { checks++; if (!(c)) { \
    fprintf(stderr,"branch compaction check %d: %s\n",__LINE__,#c);abort(); \
} } while (0)
#if SHORT_OPCODES
/* Frozen reference from 22e0cce. Deliberately retains its quadratic updates. */
static void reference_shrink(JSFunctionDef *s, DynBuf *out)
{
    DynBuf bc_out=*out;
    int i,op;
    JumpSlot *jp;
    if (OPTIMIZE) {
        /* more jump optimizations */
        int patch_offsets = 0;
        for (i = 0, jp = s->jump_slots; i < s->jump_count; i++, jp++) {
            LabelSlot *ls;
            JumpSlot *jp1;
            int j, pos, diff, delta;

            delta = 3;
            switch (op = jp->op) {
            case OP_goto16:
                delta = 1;
                /* fall thru */
            case OP_if_false:
            case OP_if_true:
            case OP_goto:
                pos = jp->pos;
                diff = s->label_slots[jp->label].addr - pos;
                if (diff >= -128 && diff <= 127 + delta) {
                    //put_u8(bc_out.buf + pos, diff);
                    jp->size = 1;
                    if (op == OP_goto16) {
                        bc_out.buf[pos - 1] = jp->op = OP_goto8;
                    } else {
                        bc_out.buf[pos - 1] = jp->op = OP_if_false8 + (op - OP_if_false);
                    }
                    goto shrink;
                } else
                if (diff == (int16_t)diff && op == OP_goto) {
                    //put_u16(bc_out.buf + pos, diff);
                    jp->size = 2;
                    delta = 2;
                    bc_out.buf[pos - 1] = jp->op = OP_goto16;
                shrink:
                    /* XXX: should reduce complexity, using 2 finger copy scheme */
                    memmove(bc_out.buf + pos + jp->size, bc_out.buf + pos + jp->size + delta,
                            bc_out.size - pos - jp->size - delta);
                    bc_out.size -= delta;
                    patch_offsets++;
                    for (j = 0, ls = s->label_slots; j < s->label_count; j++, ls++) {
                        if (ls->addr > pos)
                            ls->addr -= delta;
                    }
                    for (j = i + 1, jp1 = jp + 1; j < s->jump_count; j++, jp1++) {
                        if (jp1->pos > pos)
                            jp1->pos -= delta;
                    }
                    for (j = 0; j < s->line_number_count; j++) {
                        if (s->line_number_slots[j].pc > pos)
                            s->line_number_slots[j].pc -= delta;
                    }
                    continue;
                }
                break;
            }
        }
        if (patch_offsets) {
            JumpSlot *jp1;
            int j;
            for (j = 0, jp1 = s->jump_slots; j < s->jump_count; j++, jp1++) {
                int diff1 = s->label_slots[jp1->label].addr - jp1->pos;
                switch (jp1->size) {
                case 1:
                    put_u8(bc_out.buf + jp1->pos, diff1);
                    break;
                case 2:
                    put_u16(bc_out.buf + jp1->pos, diff1);
                    break;
                case 4:
                    put_u32(bc_out.buf + jp1->pos, diff1);
                    break;
                }
            }
        }
    }
    *out=bc_out;
}
/* Exact signed-width edges, including an already-16-bit goto. */
static void boundary(int op, int diff)
{
    DynBuf a,b;dbuf_init(&a);dbuf_init(&b);
    CHECK(!dbuf_claim(&a,70000));a.size=70000;memset(a.buf,OP_nop,a.size);
    CHECK(!dbuf_claim(&b,70000));b.size=70000;
    JumpSlot x={.op=op,.size=op==OP_goto16?2:4,.pos=33000,.label=0},y=x;
    LabelSlot lx={.addr=x.pos+diff},ly=lx;
    LineNumberSlot px={.pc=70000,.source_pos=123},py=px;
    a.buf[x.pos-1]=op;
    if(x.size==2)put_u16(a.buf+x.pos,diff);else put_u32(a.buf+x.pos,diff);
    memcpy(b.buf,a.buf,a.size);
    JSFunctionDef original={.jump_slots=&x,.jump_count=1,.label_slots=&lx,.label_count=1,
                            .line_number_slots=&px,.line_number_count=1};
    JSFunctionDef candidate={.jump_slots=&y,.jump_count=1,.label_slots=&ly,.label_count=1,
                             .line_number_slots=&py,.line_number_count=1};
    reference_shrink(&original,&a);js_bc_shrink(&candidate,&b);
    CHECK(a.size==b.size&&!memcmp(a.buf,b.buf,a.size));
    CHECK(x.op==y.op&&x.size==y.size&&x.pos==y.pos&&lx.addr==ly.addr&&px.pc==py.pc);
    dbuf_free(&a);dbuf_free(&b);
}
static uint32_t random_state=0x69ca2713;
static unsigned next_random(void)
{
    random_state^=random_state<<13;random_state^=random_state>>17;
    random_state^=random_state<<5;return random_state;
}
static void exercise(JSRuntime *rt, int count, unsigned seed)
{
    JSFunctionDef original={0},candidate={0};
    DynBuf a,b;dbuf_init(&a);dbuf_init(&b);
    random_state=seed;
    original.jump_slots=js_mallocz_rt(rt,count*sizeof(JumpSlot));
    original.label_slots=js_mallocz_rt(rt,(count+2)*sizeof(LabelSlot));
    original.line_number_slots=js_mallocz_rt(rt,(count+1)*sizeof(LineNumberSlot));
    CHECK(original.jump_slots&&original.label_slots&&original.line_number_slots);
    original.label_count=count+2;original.line_number_count=count+1;
    original.label_slots[count+1].addr=-1; /* unused unresolved label */
    for(int i=0;i<count;i++) {
        int kind=next_random()%7;
        original.label_slots[i].addr=a.size;
        original.line_number_slots[i]=(LineNumberSlot){a.size,i*31u};
        if(kind<3) {
            int ops[]={OP_if_false,OP_if_true,OP_goto};
            JumpSlot *jp=&original.jump_slots[original.jump_count++];
            jp->op=ops[kind];jp->size=4;jp->pos=a.size+1;
            jp->label=next_random()%(count+1);
            dbuf_putc(&a,jp->op);dbuf_put_u32(&a,0);
        } else if(kind==3) {
            /* Non-shrinkable branch: its operand is not at opcode+1. */
            JumpSlot *jp=&original.jump_slots[original.jump_count++];
            jp->op=OP_with_get_var;jp->size=4;jp->pos=a.size+5;
            jp->label=next_random()%(count+1);
            dbuf_putc(&a,jp->op);dbuf_put_u32(&a,next_random());
            dbuf_put_u32(&a,0);dbuf_putc(&a,next_random());
        } else if(kind==4) {
            dbuf_putc(&a,OP_get_field);dbuf_put_u32(&a,next_random());
            dbuf_put_u32(&a,next_random()); /* opaque feedback operand */
        } else {
            dbuf_putc(&a,OP_nop);
        }
    }
    original.label_slots[count].addr=a.size;
    original.line_number_slots[count]=(LineNumberSlot){a.size,count*31u};
    for(int i=0;i<original.jump_count;i++) {
        JumpSlot *jp=&original.jump_slots[i];
        put_u32(a.buf+jp->pos,original.label_slots[jp->label].addr-jp->pos);
    }
    dbuf_put(&b,a.buf,a.size);CHECK(!dbuf_error(&a)&&!dbuf_error(&b));
    candidate=original;
    candidate.jump_slots=js_malloc_rt(rt,count*sizeof(JumpSlot));
    candidate.label_slots=js_malloc_rt(rt,(count+2)*sizeof(LabelSlot));
    candidate.line_number_slots=js_malloc_rt(rt,(count+1)*sizeof(LineNumberSlot));
    CHECK(candidate.jump_slots&&candidate.label_slots&&candidate.line_number_slots);
    memcpy(candidate.jump_slots,original.jump_slots,count*sizeof(JumpSlot));
    memcpy(candidate.label_slots,original.label_slots,(count+2)*sizeof(LabelSlot));
    memcpy(candidate.line_number_slots,original.line_number_slots,(count+1)*sizeof(LineNumberSlot));
    reference_shrink(&original,&a);js_bc_shrink(&candidate,&b);
    CHECK(a.size==b.size);CHECK(!memcmp(a.buf,b.buf,a.size));
    for(int i=0;i<count+2;i++)CHECK(original.label_slots[i].addr==candidate.label_slots[i].addr);
    for(int i=0;i<count+1;i++) {
        CHECK(original.line_number_slots[i].pc==candidate.line_number_slots[i].pc);
        CHECK(original.line_number_slots[i].source_pos==candidate.line_number_slots[i].source_pos);
    }
    for(int i=0;i<original.jump_count;i++) {
        JumpSlot *x=&original.jump_slots[i],*y=&candidate.jump_slots[i];
        CHECK(x->op==y->op&&x->size==y->size&&x->pos==y->pos&&x->label==y->label);
    }
    dbuf_free(&a);dbuf_free(&b);
    js_free_rt(rt,original.jump_slots);js_free_rt(rt,original.label_slots);js_free_rt(rt,original.line_number_slots);
    js_free_rt(rt,candidate.jump_slots);js_free_rt(rt,candidate.label_slots);js_free_rt(rt,candidate.line_number_slots);
}
#endif
int main(void)
{
#if SHORT_OPCODES
    JSFunctionDef empty={0};DynBuf out;dbuf_init(&out);js_bc_shrink(&empty,&out);
    CHECK(out.size==0&&!dbuf_error(&out));dbuf_free(&out);
    const int edges[]={-32769,-32768,-32767,-129,-128,-127,0,127,128,129,130,131,32767,32768,32769};
    const int ops[]={OP_if_false,OP_if_true,OP_goto,OP_goto16};
    for(unsigned op=0;op<countof(ops);op++)
        for(unsigned n=0;n<countof(edges);n++)
            if(ops[op]!=OP_goto16||edges[n]==(int16_t)edges[n])boundary(ops[op],edges[n]);
    JSRuntime *rt=JS_NewRuntime();CHECK(rt);
    const int counts[]={1,2,17,31,127,128,129,256,1000,9000};
    for(unsigned n=0;n<countof(counts);n++)
        for(unsigned seed=1;seed<=8;seed++)exercise(rt,counts[n],seed*0x96c731u);
    JS_FreeRuntime(rt);
#endif
    printf("branch compaction: %u checks passed\n",checks);return 0;
}
