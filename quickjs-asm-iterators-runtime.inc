/* Semantic iterator and object-environment operations. Bytecode decoding,
 * branch selection, and operand-stack pointer movement belong to assembly. */

/* Existing semantic iterator routines accept an explicit operand pointer. */

int js_asm_iter_for_in_start(JSAsmState *s, JSValue *top, int offset)
{
    s->sf->cur_pc = s->pc;
    return js_for_in_start(s->b->realm, top);
}

int js_asm_iter_for_in_next(JSAsmState *s, JSValue *top, int offset)
{
    s->sf->cur_pc = s->pc;
    return js_for_in_next(s->b->realm, top);
}

int js_asm_iter_for_of_start(JSAsmState *s, JSValue *top, int offset)
{
    s->sf->cur_pc = s->pc;
    return js_for_of_start(s->b->realm, top, FALSE);
}

int js_asm_iter_for_await_of_start(JSAsmState *s, JSValue *top, int offset)
{
    s->sf->cur_pc = s->pc;
    return js_for_of_start(s->b->realm, top, TRUE);
}

int js_asm_iter_for_of_next(JSAsmState *s, JSValue *top, int offset)
{
    s->sf->cur_pc = s->pc;
    return js_for_of_next(s->b->realm, top, offset);
}

int js_asm_iter_for_await_of_next(JSAsmState *s, JSValue *top, int offset)
{
    s->sf->cur_pc = s->pc;
    return js_for_await_of_next(s->b->realm, top);
}

int js_asm_iter_iterator_get_value_done(JSAsmState *s, JSValue *top, int offset)
{
    s->sf->cur_pc = s->pc;
    return js_iterator_get_value_done(s->b->realm, top);
}

int js_asm_iter_bad_object(JSAsmState *s)
{
    JS_ThrowTypeError(s->b->realm, "iterator must return an object");
    return -1;
}
int js_asm_iter_close(JSAsmState *s, JSValue iterator)
{
    s->sf->cur_pc = s->pc;
    return JS_IteratorClose(s->b->realm, iterator, FALSE);
}
JSValue *js_asm_iter_stack_base(JSAsmState *s) { return s->stack_buf; }
void js_asm_iter_bad_nip(JSAsmState *s)
{
    JS_ThrowInternalError(s->b->realm, "nip_catch");
}

int js_asm_rt_unscopable(JSAsmState *s, JSValue obj, uint32_t atom)
{
    s->sf->cur_pc = s->pc;
    return js_has_unscopable(s->b->realm, obj, atom);
}

int js_asm_rt_delete_nothrow(JSAsmState *s, JSValue obj, uint32_t atom)
{
    s->sf->cur_pc = s->pc;
    return JS_DeleteProperty(s->b->realm, obj, atom, 0);
}

JSValue js_asm_rt_atom_value(JSAsmState *s, uint32_t atom)
{
    s->sf->cur_pc = s->pc;
    return JS_AtomToValue(s->b->realm, atom);
}

JSValue js_asm_rt_call(JSAsmState *s, JSValue method, JSValue receiver, int argc, JSValue *argv)
{
    s->sf->cur_pc = s->pc;
    return JS_Call(s->b->realm, method, receiver, argc, (JSValueConst *)argv);
}

JSValue js_asm_rt_call_free(JSAsmState *s, JSValue method, JSValue receiver, int argc, JSValue *argv)
{
    s->sf->cur_pc = s->pc;
    return JS_CallFree(s->b->realm, method, receiver, argc, (JSValueConst *)argv);
}

JSValue js_asm_rt_throw_method(JSAsmState *s, JSValue obj)
{
    s->sf->cur_pc = s->pc;
    return JS_GetProperty(s->b->realm, obj, JS_ATOM_throw);
}

JSValue js_asm_rt_return_method(JSAsmState *s, JSValue obj)
{
    s->sf->cur_pc = s->pc;
    return JS_GetProperty(s->b->realm, obj, JS_ATOM_return);
}
