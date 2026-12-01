/* Property feedback preparation and transitions. Preparation is lazy and
 * allocation failure disables optimization without creating a JS exception.
 * The IR hit path will consume this data directly; these helpers are cold. */

static JSICKind js_ic_opcode_kind(int op)
{
    switch (op) {
    case OP_get_field:
    case OP_get_field2:
    case OP_get_length:
        return JS_IC_LOAD_NAMED;
    case OP_get_array_el:
    case OP_get_array_el2:
    case OP_get_array_el3:
        return JS_IC_LOAD_KEYED;
    case OP_put_field:
        return JS_IC_STORE_NAMED;
    case OP_put_array_el:
        return JS_IC_STORE_KEYED;
    default:
        return JS_IC_NONE;
    }
}

static __maybe_unused JSFeedbackVector *
js_ic_feedback_prepare(JSRuntime *rt, JSFunctionBytecode *b)
{
    JSFeedbackVector *feedback;
    JSICFeedbackSlot *slot;
    size_t size, directory_size, count = 0;
    int pc, op, length;

    if (b->feedback)
        return b->feedback;
    /* Never scan operands as instructions, including short/temporary opcode
     * number overlap. The directory describes final executable bytecode. */
    for (pc = 0; pc < b->byte_code_len; pc += length) {
        op = b->byte_code_buf[pc];
        if (op >= OP_COUNT)
            return NULL;
        length = short_opcode_info(op).size;
        if (length <= 0 || length > b->byte_code_len - pc)
            return NULL;
        if (js_ic_opcode_kind(op) != JS_IC_NONE)
            count++;
    }
    if (!count || count > (SIZE_MAX - sizeof(*feedback)) / sizeof(*slot))
        return NULL;
    size = sizeof(*feedback) + count * sizeof(*slot);
    /* A 32-bit byte offset avoids index multiplication or an index-width
     * branch on every hit. Oversized optional caches use the original path. */
    if (size > UINT32_MAX || (size_t)b->byte_code_len + 1 > SIZE_MAX / sizeof(uint32_t))
        return NULL;
    directory_size = ((size_t)b->byte_code_len + 1) * sizeof(uint32_t);
    if (directory_size > SIZE_MAX - size)
        return NULL;
    feedback = js_mallocz_rt(rt, size + directory_size);
    if (!feedback)
        return NULL;
    feedback->slot_count = count;
    feedback->allocation_size = size + directory_size;
    feedback->bytecode_start = b->byte_code_buf;
    feedback->pc_map = (uint32_t *)((uint8_t *)feedback + size);
    /* Unsigned address arithmetic lets the IR form pc_map[end-PC] with one
     * scaled PC add. The resulting load address is inside the allocated map;
     * no out-of-object C pointer is ever formed. Zero selects the old path. */
    feedback->pc_bias = (uintptr_t)feedback->pc_map -
        (uintptr_t)b->byte_code_buf * sizeof(*feedback->pc_map);
    slot = feedback->slots;
    for (pc = 0; pc < b->byte_code_len; pc += length) {
        JSICKind kind;
        op = b->byte_code_buf[pc];
        length = short_opcode_info(op).size;
        kind = js_ic_opcode_kind(op);
        if (kind == JS_IC_NONE)
            continue;
        slot->pc_offset = pc;
        slot->opcode = op;
        slot->kind = kind;
        feedback->pc_map[pc + length] = (uint8_t *)slot - (uint8_t *)feedback;
        if (op == OP_get_length)
            slot->atom = JS_ATOM_length;
        else if (kind == JS_IC_LOAD_NAMED || kind == JS_IC_STORE_NAMED)
            slot->atom = get_u32(b->byte_code_buf + pc + 1);
        slot++;
    }
    /* No JS callbacks, GC entry or executing bytecode between construction
     * and publication. The bytecode owns all borrowed slot atoms. */
    b->feedback = feedback;
    return feedback;
}

static __maybe_unused JSICFeedbackSlot *
js_ic_feedback_find(JSFeedbackVector *feedback, uint32_t pc_offset)
{
    uint32_t lo = 0, hi;
    if (!feedback)
        return NULL;
    hi = feedback->slot_count;
    while (lo < hi) {
        uint32_t mid = lo + (hi - lo) / 2;
        JSICFeedbackSlot *slot = &feedback->slots[mid];
        if (slot->pc_offset == pc_offset)
            return slot;
        if (slot->pc_offset < pc_offset)
            lo = mid + 1;
        else
            hi = mid;
    }
    return NULL;
}

static void js_ic_feedback_clear_slot(JSRuntime *rt, JSICFeedbackSlot *slot)
{
    uint32_t i;
    if (slot->state == JS_IC_MONOMORPHIC) {
        JS_FreeAtomRT(rt, slot->monomorphic.key);
    } else if (slot->state == JS_IC_POLYMORPHIC) {
        for (i = 0; i < slot->count; i++)
            JS_FreeAtomRT(rt, slot->polymorphic[i].key);
        js_free_rt(rt, slot->polymorphic);
    }
    memset(&slot->monomorphic, 0, sizeof(slot->monomorphic));
    slot->polymorphic = NULL;
    slot->count = 0;
}

static BOOL js_ic_handler_same_guard(const JSICHandler *a,
                                    const JSICHandler *b)
{
    return a->shape_id == b->shape_id && a->key == b->key &&
           a->class_id == b->class_id;
}

static void js_ic_handler_copy(JSRuntime *rt, JSICHandler *target,
                               const JSICHandler *source)
{
    *target = *source;
    target->fast_guard = source->class_id | ((uint32_t)source->kind << 16);
    target->key = JS_DupAtomRT(rt, source->key);
}

static __maybe_unused void js_ic_feedback_record(JSRuntime *rt,
                                                JSICFeedbackSlot *slot,
                                                const JSICHandler *handler)
{
    uint32_t i;
    assert(handler->shape_id != 0);
    switch (slot->state) {
    case JS_IC_UNINITIALIZED:
        js_ic_handler_copy(rt, &slot->monomorphic, handler);
        slot->count = 1;
        slot->state = JS_IC_MONOMORPHIC;
        return;
    case JS_IC_MONOMORPHIC:
        if (js_ic_handler_same_guard(&slot->monomorphic, handler)) {
            slot->monomorphic = *handler;
            slot->monomorphic.fast_guard = handler->class_id | ((uint32_t)handler->kind << 16);
            return;
        }
        slot->polymorphic = js_malloc_rt(rt, JS_IC_MAX_POLYMORPHIC *
                                        sizeof(*slot->polymorphic));
        if (!slot->polymorphic) {
            js_ic_feedback_clear_slot(rt, slot);
            slot->state = JS_IC_GENERIC;
            return;
        }
        /* Transfer the retained monomorphic key, do not retain it twice. */
        slot->polymorphic[0] = slot->monomorphic;
        /* Keep a borrowed mirror of entry zero for the primary fast check.
         * The array owns this key; the mirror never adds a reference. */
        js_ic_handler_copy(rt, &slot->polymorphic[1], handler);
        slot->count = 2;
        slot->state = JS_IC_POLYMORPHIC;
        return;
    case JS_IC_POLYMORPHIC:
        for (i = 0; i < slot->count; i++) {
            if (js_ic_handler_same_guard(&slot->polymorphic[i], handler)) {
                slot->polymorphic[i] = *handler;
                slot->polymorphic[i].fast_guard = handler->class_id | ((uint32_t)handler->kind << 16);
                if (!i)
                    slot->monomorphic = slot->polymorphic[i];
                return;
            }
        }
        if (slot->count < JS_IC_MAX_POLYMORPHIC) {
            js_ic_handler_copy(rt, &slot->polymorphic[slot->count++], handler);
            return;
        }
        js_ic_feedback_clear_slot(rt, slot);
        slot->state = JS_IC_MEGAMORPHIC;
        return;
    case JS_IC_MEGAMORPHIC:
    case JS_IC_GENERIC:
        return;
    default:
        abort();
    }
}

static void js_ic_feedback_free(JSRuntime *rt, JSFeedbackVector *feedback)
{
    uint32_t i;
    if (!feedback || feedback == &js_ic_disabled_feedback)
        return;
    for (i = 0; i < feedback->slot_count; i++)
        js_ic_feedback_clear_slot(rt, &feedback->slots[i]);
    js_free_rt(rt, feedback);
}

#ifdef CONFIG_IC_TEST
static uint64_t js_ic_test_named_misses[2];
#endif

/* Classification does not invoke getters, proxies, user code or GC. The
 * original IR path remains responsible for the actual operation on a miss. */
static __maybe_unused void js_ic_named_record(JSRuntime *rt, JSFunctionBytecode *b,
    uint32_t pc_offset, JSValueConst receiver, JSAtom atom, BOOL store)
{
    JSFeedbackVector *feedback;
    JSICFeedbackSlot *slot;
    JSProperty *value;
    JSShapeProperty *property;
    JSObject *object;
    JSICHandler handler = {0};
#ifdef CONFIG_IC_TEST
    js_ic_test_named_misses[store]++;
#endif
    if (JS_VALUE_GET_TAG(receiver) != JS_TAG_OBJECT)
        return;
    object = JS_VALUE_GET_OBJ(receiver);
    if (!object->shape->ic_shape_id)
        return;
    feedback = js_ic_feedback_prepare(rt, b);
    if (!feedback) {
        b->feedback = &js_ic_disabled_feedback;
        return;
    }
    slot = js_ic_feedback_find(feedback, pc_offset);
    if (!slot || slot->atom != atom)
        return;
    handler.shape_id = object->shape->ic_shape_id;
    handler.class_id = object->class_id;
    handler.key = atom;
    handler.kind = JS_IC_FALLBACK;
    property = find_own_property(&value, object, atom);
    if (property && !(property->flags & JS_PROP_TMASK) &&
        (!store || ((property->flags & (JS_PROP_WRITABLE | JS_PROP_LENGTH)) == JS_PROP_WRITABLE))) {
        handler.kind = store ? JS_IC_STORE_FIELD : JS_IC_LOAD_FIELD;
        handler.property_index = property - get_shape_prop(object->shape);
        handler.flags = property->flags;
    }
    js_ic_feedback_record(rt, slot, &handler);
}
