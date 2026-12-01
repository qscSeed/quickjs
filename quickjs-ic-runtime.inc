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
    size_t size, count = 0;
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
    feedback = js_mallocz_rt(rt, size);
    if (!feedback)
        return NULL;
    feedback->slot_count = count;
    feedback->bytecode_length = b->byte_code_len;
    feedback->allocation_size = size;
    feedback->bytecode_start = b->byte_code_buf;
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
        /* Compile-time slots are dense and canonical, including keyed sites.
         * Never publish a vector for an inconsistent executable encoding. */
        if (get_u32(b->byte_code_buf + pc + length - 4) != (uint32_t)(slot - feedback->slots)) {
            js_free_rt(rt, feedback);
            return NULL;
        }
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
    uint32_t index, length;
    int op;
    if (!feedback || pc_offset >= feedback->bytecode_length)
        return NULL;
    op = feedback->bytecode_start[pc_offset];
    if (op >= OP_COUNT || js_ic_opcode_kind(op) == JS_IC_NONE)
        return NULL;
    length = short_opcode_info(op).size;
    if (length > feedback->bytecode_length - pc_offset)
        return NULL;
    index = get_u32(feedback->bytecode_start + pc_offset + length - 4);
    if (index >= feedback->slot_count || feedback->slots[index].pc_offset != pc_offset)
        return NULL;
    return &feedback->slots[index];
}

static void js_ic_cell_release(JSRuntime *rt, JSICValidityCell *cell)
{
    uint32_t i;
    if (!cell)
        return;
    assert(cell->ref_count != 0);
    if (--cell->ref_count)
        return;
    for (i = 0; i < cell->dependency_count; i++) {
        JSICDependency *dependency = &cell->dependencies[i];
        if (dependency->shape) {
            *dependency->previous = dependency->next;
            if (dependency->next)
                dependency->next->previous = dependency->previous;
        }
    }
    js_free_rt(rt, cell);
}

static JSICValidityCell *js_ic_cell_new(JSRuntime *rt, JSObject *root,
    JSObject *holder, uint32_t depth, BOOL watch_root)
{
    size_t count = (size_t)depth + watch_root;
    JSICValidityCell *cell;
    JSObject *object = watch_root ? root : root->shape->proto;
    if (count > (SIZE_MAX - sizeof(*cell)) / sizeof(JSICDependency) || count > UINT32_MAX)
        return NULL;
    cell = js_mallocz_rt(rt, sizeof(*cell) + count * sizeof(JSICDependency));
    if (!cell)
        return NULL;
    cell->ref_count = 1;
    cell->valid = 1;
    cell->holder = holder;
    cell->dependency_count = count;
    for (size_t i = 0; i < count; i++) {
        JSShape *shape = object->shape;
        JSICDependency *dependency = &cell->dependencies[i];
        dependency->shape = shape;
        dependency->cell = cell;
        dependency->previous = &shape->ic_dependencies;
        dependency->next = shape->ic_dependencies;
        if (dependency->next)
            dependency->next->previous = &dependency->next;
        shape->ic_dependencies = dependency;
        object = shape->proto;
    }
    return cell;
}

static void js_ic_handler_clear(JSRuntime *rt, JSICHandler *handler)
{
    JS_FreeAtomRT(rt, handler->key);
    js_ic_cell_release(rt, handler->validity);
}

static void js_ic_feedback_clear_slot(JSRuntime *rt, JSICFeedbackSlot *slot)
{
    uint32_t i;
    if (slot->state == JS_IC_MONOMORPHIC) {
        js_ic_handler_clear(rt, &slot->monomorphic);
    } else if (slot->state == JS_IC_POLYMORPHIC) {
        for (i = 0; i < slot->count; i++)
            js_ic_handler_clear(rt, &slot->polymorphic[i]);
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
    if (target->validity)
        target->validity->ref_count++;
}

static void js_ic_handler_replace(JSRuntime *rt, JSICHandler *target,
                                   const JSICHandler *source)
{
    JSICHandler copy;
    js_ic_handler_copy(rt, &copy, source);
    js_ic_handler_clear(rt, target);
    *target = copy;
}

/* Use the same scalar hash in generated IR. Exact guards, not the hash,
 * establish correctness; collisions can only evict or miss. */
static uint32_t js_ic_mega_hash(const JSICHandler *handler)
{
    return (uint32_t)handler->shape_id ^ (uint32_t)(handler->shape_id >> 32) ^
        handler->key ^ ((uint32_t)handler->class_id << JS_IC_MEGA_CLASS_SHIFT);
}

static uint32_t js_ic_mega_secondary(uint32_t hash, JSAtom atom)
{
    return ((hash >> JS_IC_MEGA_PRIMARY_BITS) ^ hash ^ (atom << JS_IC_MEGA_KEY_SHIFT)) &
        ((1U << JS_IC_MEGA_SECONDARY_BITS) - 1);
}

static void js_ic_mega_clear_entry(JSRuntime *rt, JSICHandler *entry)
{
    if (entry->shape_id)
        js_ic_handler_clear(rt, entry);
    memset(entry, 0, sizeof(*entry));
}

static void js_ic_mega_free(JSRuntime *rt)
{
    JSICMegamorphicCache *cache = rt->ic_mega;
    if (!cache)
        return;
    rt->ic_mega = NULL;
    for (unsigned store = 0; store < 2; store++) {
        for (unsigned i = 0; i < (1U << JS_IC_MEGA_PRIMARY_BITS); i++)
            js_ic_mega_clear_entry(rt, &cache->primary[store][i]);
        for (unsigned i = 0; i < (1U << JS_IC_MEGA_SECONDARY_BITS); i++)
            js_ic_mega_clear_entry(rt, &cache->secondary[store][i]);
    }
    js_free_rt(rt, cache);
}

static void js_ic_mega_record(JSRuntime *rt, const JSICHandler *source, BOOL store)
{
    JSICHandler copy;
    JSICMegamorphicCache *cache = rt->ic_mega;
    uint32_t hash = js_ic_mega_hash(source);
    JSICHandler *primary = &cache->primary[store][hash & ((1U << JS_IC_MEGA_PRIMARY_BITS) - 1)];
    JSICHandler *secondary = &cache->secondary[store][js_ic_mega_secondary(hash, source->key)];
    /* The source may alias an entry that insertion or victim movement evicts. */
    js_ic_handler_copy(rt, &copy, source);
    if (js_ic_handler_same_guard(primary, &copy)) {
        js_ic_mega_clear_entry(rt, primary);
    } else {
        if (js_ic_handler_same_guard(secondary, &copy))
            js_ic_mega_clear_entry(rt, secondary);
        if (primary->shape_id) {
            uint32_t victim_hash = js_ic_mega_hash(primary);
            JSICHandler *victim = &cache->secondary[store][js_ic_mega_secondary(victim_hash, primary->key)];
            js_ic_mega_clear_entry(rt, victim);
            *victim = *primary; /* move the retained key/cell, no extra owner */
        }
    }
    *primary = copy;
}

/* Keyed polymorphism describes layouts for one name. A different name uses
 * the shared (layout, key, class) table rather than a linear name search.
 * Copy metadata before clearing the old owners, including validity cells. */
static void js_ic_feedback_promote(JSRuntime *rt, JSICFeedbackSlot *slot,
                                   const JSICHandler *handler)
{
    if (!rt->ic_mega)
        rt->ic_mega = js_mallocz_rt(rt, sizeof(*rt->ic_mega));
    if (!rt->ic_mega) {
        js_ic_feedback_clear_slot(rt, slot);
        slot->state = JS_IC_GENERIC;
        return;
    }
    BOOL store = slot->kind == JS_IC_STORE_NAMED || slot->kind == JS_IC_STORE_KEYED;
    if (slot->state == JS_IC_MONOMORPHIC)
        js_ic_mega_record(rt, &slot->monomorphic, store);
    else
        for (uint32_t i = 0; i < slot->count; i++)
            js_ic_mega_record(rt, &slot->polymorphic[i], store);
    js_ic_mega_record(rt, handler, store);
    js_ic_feedback_clear_slot(rt, slot);
    slot->state = JS_IC_MEGAMORPHIC;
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
            js_ic_handler_replace(rt, &slot->monomorphic, handler);
            return;
        }
        if ((slot->kind == JS_IC_LOAD_KEYED || slot->kind == JS_IC_STORE_KEYED) &&
            slot->monomorphic.key != handler->key) {
            js_ic_feedback_promote(rt, slot, handler);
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
        if ((slot->kind == JS_IC_LOAD_KEYED || slot->kind == JS_IC_STORE_KEYED) &&
            slot->monomorphic.key != handler->key) {
            js_ic_feedback_promote(rt, slot, handler);
            return;
        }
        for (i = 0; i < slot->count; i++) {
            if (js_ic_handler_same_guard(&slot->polymorphic[i], handler)) {
                js_ic_handler_replace(rt, &slot->polymorphic[i], handler);
                if (!i)
                    slot->monomorphic = slot->polymorphic[i];
                return;
            }
        }
        if (slot->count < JS_IC_MAX_POLYMORPHIC) {
            js_ic_handler_copy(rt, &slot->polymorphic[slot->count++], handler);
            return;
        }
        js_ic_feedback_promote(rt, slot, handler);
        return;
    case JS_IC_MEGAMORPHIC:
        if (rt->ic_mega)
            js_ic_mega_record(rt, handler, slot->kind == JS_IC_STORE_NAMED || slot->kind == JS_IC_STORE_KEYED);
        return;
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
static uint64_t js_ic_test_keyed_misses[2];
#endif

static BOOL js_ic_can_walk(JSObject *object, JSAtom atom)
{
    if (!object->is_exotic)
        return TRUE;
    if (object->class_id == JS_CLASS_ARRAY && object->fast_array && !__JS_AtomIsTaggedInt(atom))
        return TRUE;
    return atom == JS_ATOM_length && object->class_id >= JS_CLASS_UINT8C_ARRAY &&
        object->class_id <= JS_CLASS_FLOAT64_ARRAY;
}

static BOOL js_ic_is_typed_length(JSObject *root, JSProperty *property, int flags)
{
    JSObject *getter;
    if (root->class_id < JS_CLASS_UINT8C_ARRAY || root->class_id > JS_CLASS_FLOAT64_ARRAY ||
        (flags & JS_PROP_TMASK) != JS_PROP_GETSET)
        return FALSE;
    getter = property->u.getset.getter;
    return getter && getter->class_id == JS_CLASS_C_FUNCTION &&
        getter->u.cfunc.cproto == JS_CFUNC_getter &&
        getter->u.cfunc.c_function.getter == js_typed_array_get_length;
}

/* Classification does not invoke getters, proxies, user code or GC. The
 * original IR path remains responsible for the actual operation on a miss. */
static __maybe_unused void js_ic_record(JSRuntime *rt, JSFunctionBytecode *b,
    uint32_t pc_offset, JSValueConst receiver, JSAtom atom, BOOL store, BOOL keyed)
{
    JSFeedbackVector *feedback;
    JSICFeedbackSlot *slot;
    JSProperty *value;
    JSShapeProperty *property;
    JSObject *object;
    JSICHandler handler = {0};
    JSObject *holder;
    uint32_t depth = 0;
#ifdef CONFIG_IC_TEST
    if (keyed) js_ic_test_keyed_misses[store]++;
    else js_ic_test_named_misses[store]++;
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
    if (!slot || (keyed ? slot->kind != (store ? JS_IC_STORE_KEYED : JS_IC_LOAD_KEYED) :
                           slot->atom != atom))
        return;
    handler.shape_id = object->shape->ic_shape_id;
    handler.class_id = object->class_id;
    handler.key = atom;
    handler.kind = JS_IC_FALLBACK;
    holder = object;
    for (;;) {
        property = find_own_property(&value, holder, atom);
        if (property || store || !js_ic_can_walk(holder, atom))
            break;
        if (!holder->shape->proto) {
            handler.kind = JS_IC_LOAD_MISSING;
            break;
        }
        if (depth == UINT32_MAX)
            break;
        holder = holder->shape->proto;
        depth++;
    }
    if (property && !(property->flags & JS_PROP_TMASK) &&
        (!store || ((property->flags & (JS_PROP_WRITABLE | JS_PROP_LENGTH)) == JS_PROP_WRITABLE))) {
        handler.kind = store ? JS_IC_STORE_FIELD : depth ? JS_IC_LOAD_PROTO_FIELD : JS_IC_LOAD_FIELD;
        handler.property_index = property - get_shape_prop(holder->shape);
        handler.flags = property->flags;
    } else if (property && !store && (property->flags & JS_PROP_TMASK) == JS_PROP_GETSET) {
        handler.kind = atom == JS_ATOM_length && js_ic_is_typed_length(object, value, property->flags) ?
            JS_IC_TYPED_ARRAY_LENGTH : JS_IC_LOAD_GETTER;
        handler.property_index = property - get_shape_prop(holder->shape);
    }
    if (!store && handler.kind != JS_IC_FALLBACK &&
        (depth || handler.kind == JS_IC_TYPED_ARRAY_LENGTH)) {
        handler.validity = js_ic_cell_new(rt, object, holder, depth,
                                         handler.kind == JS_IC_TYPED_ARRAY_LENGTH);
        if (!handler.validity)
            handler.kind = JS_IC_FALLBACK;
    }
    js_ic_feedback_record(rt, slot, &handler);
    js_ic_cell_release(rt, handler.validity);
}

static __maybe_unused void js_ic_named_record(JSRuntime *rt, JSFunctionBytecode *b,
    uint32_t pc_offset, JSValueConst receiver, JSAtom atom, BOOL store)
{ js_ic_record(rt, b, pc_offset, receiver, atom, store, FALSE); }

static __maybe_unused void js_ic_keyed_record(JSRuntime *rt, JSFunctionBytecode *b,
    uint32_t pc_offset, JSValueConst receiver, JSAtom atom, BOOL store)
{ js_ic_record(rt, b, pc_offset, receiver, atom, store, TRUE); }
