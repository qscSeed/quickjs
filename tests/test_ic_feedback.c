/* Exercise feedback against real compiler/reader output and runtime ownership.
 * Compiled slot operands and fresh runtime vectors are checked separately. */
#include "../quickjs.c"
#include "ic-site-test.h"

static unsigned checks;
#define CHECK(condition) do { \
    checks++; \
    if (!(condition)) { \
        fprintf(stderr, "IC feedback check %d: %s\n", __LINE__, #condition); \
        abort(); \
    } \
} while (0)

static JSValue eval(JSContext *ctx, const char *source, int flags)
{
    JSValue value = JS_Eval(ctx, source, strlen(source), "<ic-feedback>", flags);
    CHECK(!JS_IsException(value));
    return value;
}

static JSFunctionBytecode *function_bytecode(JSValue value)
{
    JSObject *object;
    CHECK(JS_IsObject(value));
    object = JS_VALUE_GET_OBJ(value);
    CHECK(object->class_id == JS_CLASS_BYTECODE_FUNCTION);
    return object->u.func.function_bytecode;
}

static void check_directory(JSContext *ctx)
{
    JSValue function = eval(ctx,
        "(function(o,k,v){o.a;o.a;o[k];o[k]=v;o.b=v;return o.length;})",
        JS_EVAL_TYPE_GLOBAL);
    JSFunctionBytecode *b = function_bytecode(function);
    JSFeedbackVector *feedback;
    unsigned kinds[JS_IC_STORE_KEYED + 1] = {0};
    uint32_t i;
    CHECK(js_ic_feedback(b) == NULL);
    JSMemoryUsage before, after;
    JS_ComputeMemoryUsage(ctx->rt, &before);
    feedback = js_ic_feedback_prepare(ctx->rt, b);
    JS_ComputeMemoryUsage(ctx->rt, &after);
    CHECK(feedback && feedback->slot_count == 6);
    CHECK(feedback->bytecode_start == b->byte_code_buf && feedback->bytecode_length == (uint32_t)b->byte_code_len);
    CHECK(js_ic_feedback_prepare(ctx->rt, b) == feedback);
    CHECK(after.js_func_size - before.js_func_size == (int64_t)feedback->allocation_size);
    CHECK(js_ic_feedback_find(feedback, UINT32_MAX) == NULL);
    for (i = 0; i < feedback->slot_count; i++) {
        JSICFeedbackSlot *slot = &feedback->slots[i];
        uint32_t pc = ic_site_pc(b, i);
        CHECK(pc != UINT32_MAX);
        int op = b->byte_code_buf[pc];
        CHECK(js_ic_opcode_kind(op) == slot->kind);
        CHECK(js_ic_metadata_kind(b->byte_code_buf + b->byte_code_len, i) == slot->kind);
        CHECK(js_ic_feedback_find(feedback, pc) == slot);
        uint32_t end = pc + short_opcode_info(op).size;
        CHECK(get_u32(b->byte_code_buf + end - 4) == i);
        CHECK((uint8_t *)&feedback->slots[i] == (uint8_t *)feedback +
              offsetof(JSFeedbackVector, slots) + i * sizeof(JSICFeedbackSlot));
        CHECK(slot->state == JS_IC_UNINITIALIZED && slot->count == 0);
        CHECK(slot->polymorphic == NULL);
        kinds[slot->kind]++;
    }
    CHECK(kinds[JS_IC_LOAD_NAMED] == 3);
    CHECK(kinds[JS_IC_LOAD_KEYED] == 1);
    CHECK(kinds[JS_IC_STORE_NAMED] == 1);
    CHECK(kinds[JS_IC_STORE_KEYED] == 1);
    JS_FreeValue(ctx, function);
}

static void check_cleanup(JSContext *ctx)
{
    JSValue function = eval(ctx, "(function(o,k,v){o[k];o[k]=v;})", JS_EVAL_TYPE_GLOBAL);
    JSFeedbackVector *feedback = js_ic_feedback_prepare(ctx->rt, function_bytecode(function));
    CHECK(feedback && feedback->slot_count == 2);
    JSAtom keys[3];
    for (unsigned i = 0; i < countof(keys); i++) {
        char name[32];
        snprintf(name, sizeof(name), "ic-cleanup-key-%u", i);
        keys[i] = JS_NewAtom(ctx, name);
        CHECK(js_rc(ctx->rt->atom_array[keys[i]])->ref_count == 1);
        JSICHandler handler = { .shape_id = i + 1, .key = keys[i],
            .class_id = JS_CLASS_OBJECT, .kind = JS_IC_LOAD_FIELD };
        js_ic_feedback_record(ctx->rt, &feedback->slots[i ? 1 : 0], &handler);
        CHECK(js_rc(ctx->rt->atom_array[keys[i]])->ref_count == 2);
    }
    CHECK(feedback->slots[0].state == JS_IC_MONOMORPHIC);
    CHECK(feedback->slots[1].state == JS_IC_MEGAMORPHIC);
    JS_FreeValue(ctx, function);
    JS_RunGC(ctx->rt);
    CHECK(js_rc(ctx->rt->atom_array[keys[0]])->ref_count == 1);
    CHECK(js_rc(ctx->rt->atom_array[keys[1]])->ref_count == 2);
    CHECK(js_rc(ctx->rt->atom_array[keys[2]])->ref_count == 2);
    js_ic_mega_free(ctx->rt);
    for (unsigned i = 0; i < countof(keys); i++) {
        CHECK(js_rc(ctx->rt->atom_array[keys[i]])->ref_count == 1);
        JS_FreeAtom(ctx, keys[i]);
    }
}

static void check_closure_sharing(JSContext *ctx)
{
    JSValue factory = eval(ctx, "(function(){return function(o){return o.x;}})",
                           JS_EVAL_TYPE_GLOBAL);
    JSValue first = JS_Call(ctx, factory, JS_UNDEFINED, 0, NULL);
    JSValue second = JS_Call(ctx, factory, JS_UNDEFINED, 0, NULL);
    JSFunctionBytecode *a = function_bytecode(first);
    JSFunctionBytecode *b = function_bytecode(second);
    CHECK(JS_VALUE_GET_PTR(first) != JS_VALUE_GET_PTR(second));
    CHECK(a == b);
    CHECK(js_ic_feedback_prepare(ctx->rt, a) == js_ic_feedback_prepare(ctx->rt, b));
    JS_FreeValue(ctx, first);
    JS_RunGC(ctx->rt);
    CHECK(js_ic_feedback(b) && js_ic_feedback(b)->slot_count == 1);
    JS_FreeValue(ctx, second);
    JS_FreeValue(ctx, factory);
}

static void check_state_and_keys(JSContext *ctx)
{
    JSValue function = eval(ctx, "(function(o,k){return o[k];})",
                            JS_EVAL_TYPE_GLOBAL);
    JSFunctionBytecode *b = function_bytecode(function);
    JSFeedbackVector *feedback = js_ic_feedback_prepare(ctx->rt, b);
    JSICFeedbackSlot *slot;
    JSICHandler handler = { .shape_id = 1, .class_id = JS_CLASS_OBJECT,
                            .kind = JS_IC_LOAD_FIELD };
    unsigned i;
    CHECK(feedback && feedback->slot_count == 1);
    slot = feedback->slots;
    handler.key = JS_NewAtom(ctx, "retained-key-0");
    CHECK(handler.key != JS_ATOM_NULL);
    js_ic_feedback_record(ctx->rt, slot, &handler);
    CHECK(slot->state == JS_IC_MONOMORPHIC && slot->count == 1);
    CHECK(slot->monomorphic.fast_guard == ((uint32_t)handler.class_id | (uint32_t)handler.kind << 16));
    JS_FreeAtom(ctx, handler.key);
    JS_RunGC(ctx->rt);
    JSValue key = JS_AtomToString(ctx, slot->monomorphic.key);
    const char *text = JS_ToCString(ctx, key);
    CHECK(text && !strcmp(text, "retained-key-0"));
    JS_FreeCString(ctx, text);
    JS_FreeValue(ctx, key);
    handler.property_index = 7;
    js_ic_feedback_record(ctx->rt, slot, &handler);
    CHECK(slot->count == 1 && slot->monomorphic.property_index == 7);
    for (i = 2; i <= JS_IC_MAX_POLYMORPHIC; i++) {
        handler.shape_id = i;
        handler.key = JS_DupAtom(ctx, slot->monomorphic.key);
        js_ic_feedback_record(ctx->rt, slot, &handler);
        JS_FreeAtom(ctx, handler.key);
        CHECK(slot->state == JS_IC_POLYMORPHIC && slot->count == i);
        CHECK(slot->monomorphic.shape_id == i);
    }
    JS_RunGC(ctx->rt);
    handler = slot->polymorphic[1];
    handler.property_index = 42;
    js_ic_feedback_record(ctx->rt, slot, &handler);
    CHECK(slot->count == JS_IC_MAX_POLYMORPHIC);
    CHECK(slot->polymorphic[1].property_index == 42);
    handler.shape_id = 100;
    handler.key = JS_NewAtom(ctx, "megamorphic-key");
    js_ic_feedback_record(ctx->rt, slot, &handler);
    CHECK(slot->state == JS_IC_MEGAMORPHIC && slot->count == 0);
    CHECK(slot->polymorphic == NULL && slot->monomorphic.shape_id == 0);
    js_ic_feedback_record(ctx->rt, slot, &handler);
    CHECK(slot->state == JS_IC_MEGAMORPHIC);
    JS_FreeAtom(ctx, handler.key);
    JS_FreeValue(ctx, function);
}

/* Every publication derives the packed guard from class/kind, even when the
 * source aliases live metadata or contains a stale/poisoned packed value. */
static void check_packed_guard(JSContext *ctx)
{
    const uint16_t classes[]={0,JS_CLASS_OBJECT,UINT16_MAX};
    for(unsigned cl=0;cl<countof(classes);cl++) {
        for(unsigned kind=JS_IC_LOAD_FIELD;kind<=JS_IC_STORE_TRANSITION;kind++) {
            JSICHandler source={.shape_id=1,.class_id=classes[cl],.kind=kind,
                                .flags=0xff,.fast_guard=UINT32_MAX},copy;
            js_ic_handler_copy(ctx->rt,&copy,&source);
            CHECK(copy.fast_guard==((uint32_t)copy.class_id|((uint32_t)copy.kind<<16)));
            copy.fast_guard=0xdeadbeef;
            js_ic_handler_replace(ctx->rt,&copy,&copy);
            CHECK(copy.fast_guard==((uint32_t)copy.class_id|((uint32_t)copy.kind<<16)));
            js_ic_handler_clear(ctx->rt,&copy);
        }
    }
    JSValue fn=eval(ctx,"(function(o){return o.x;})",JS_EVAL_TYPE_GLOBAL);
    JSFeedbackVector *feedback=js_ic_feedback_prepare(ctx->rt,function_bytecode(fn));
    CHECK(feedback&&feedback->slot_count==1);
    JSICFeedbackSlot *slot=feedback->slots;
    JSICHandler source={.key=get_u32(function_bytecode(fn)->byte_code_buf+ic_site_pc(function_bytecode(fn),0)+1),.class_id=JS_CLASS_OBJECT,.kind=JS_IC_LOAD_PROTO_FIELD,
                        .fast_guard=UINT32_MAX};
    for(unsigned shape=1;shape<=JS_IC_MAX_POLYMORPHIC;shape++) {
        source.shape_id=shape;js_ic_feedback_record(ctx->rt,slot,&source);
        CHECK(slot->monomorphic.fast_guard==((uint32_t)source.class_id|((uint32_t)source.kind<<16)));
    }
    CHECK(slot->state==JS_IC_POLYMORPHIC);
    for(unsigned i=0;i<slot->count;i++) {
        JSICHandler *entry=&slot->polymorphic[i];
        source=*entry;source.kind=JS_IC_LOAD_GETTER;source.fast_guard=0xdeadbeef;
        js_ic_feedback_record(ctx->rt,slot,&source);
        CHECK(entry->fast_guard==((uint32_t)source.class_id|((uint32_t)source.kind<<16)));
        if(!i)CHECK(slot->monomorphic.fast_guard==entry->fast_guard);
    }
    source.shape_id=100;source.fast_guard=0;js_ic_feedback_record(ctx->rt,slot,&source);
    CHECK(slot->state==JS_IC_MEGAMORPHIC&&ctx->rt->ic_mega);
    for(unsigned table=0;table<2;table++) {
        JSICHandler *entries=table?ctx->rt->ic_mega->secondary[0]:ctx->rt->ic_mega->primary[0];
        unsigned size=1u<<(table?JS_IC_MEGA_SECONDARY_BITS:JS_IC_MEGA_PRIMARY_BITS);
        for(unsigned i=0;i<size;i++)if(entries[i].shape_id)
            CHECK(entries[i].fast_guard==((uint32_t)entries[i].class_id|((uint32_t)entries[i].kind<<16)));
    }
    JS_FreeValue(ctx,fn);
}

static void check_serialization(JSContext *ctx)
{
    const char *source = "globalThis.icAnswer=({value:42}).value;";
    JSValue code = eval(ctx, source, JS_EVAL_TYPE_GLOBAL | JS_EVAL_FLAG_COMPILE_ONLY);
    JSFunctionBytecode *b = JS_VALUE_GET_PTR(code);
    size_t cold_len, warm_len;
    uint8_t *cold = JS_WriteObject(ctx, &cold_len, code, JS_WRITE_OBJ_BYTECODE);
    CHECK(cold != NULL);
    CHECK(js_ic_feedback_prepare(ctx->rt, b) != NULL);
    JSICHandler handler = { .shape_id = 99, .key = get_u32(b->byte_code_buf+ic_site_pc(b,0)+1),
                            .class_id = JS_CLASS_OBJECT, .kind = JS_IC_LOAD_FIELD };
    js_ic_feedback_record(ctx->rt, &js_ic_feedback(b)->slots[0], &handler);
    uint8_t *warm = JS_WriteObject(ctx, &warm_len, code, JS_WRITE_OBJ_BYTECODE);
    CHECK(warm && cold_len == warm_len && !memcmp(cold, warm, cold_len));
    for (unsigned rom = 0; rom < 2; rom++) {
        JSValue loaded = JS_ReadObject(ctx, warm, warm_len,
            JS_READ_OBJ_BYTECODE | (rom ? JS_READ_OBJ_ROM_DATA : 0));
        CHECK(!JS_IsException(loaded));
        JSFunctionBytecode *copy = JS_VALUE_GET_PTR(loaded);
        CHECK(js_ic_feedback(copy) == NULL);
        CHECK(js_ic_feedback_prepare(ctx->rt, copy)->slot_count == js_ic_feedback(b)->slot_count);
        CHECK(js_ic_feedback(copy) != js_ic_feedback(b));
        JSValue result = JS_EvalFunction(ctx, loaded);
        CHECK(!JS_IsException(result));
        JS_FreeValue(ctx, result);
        JSValue global = JS_GetGlobalObject(ctx);
        JSValue answer = JS_GetPropertyStr(ctx, global, "icAnswer");
        int n;
        CHECK(JS_ToInt32(ctx, &n, answer) == 0 && n == 42);
        JS_FreeValue(ctx, answer);
        JS_FreeValue(ctx, global);
    }
    js_free(ctx, warm);
    js_free(ctx, cold);
    JS_FreeValue(ctx, code);
}

static void check_oom(JSContext *ctx)
{
    char source[2048] = "(function(o){";
    for (unsigned i = 0; i < 32; i++)
        strcat(source, "o.field;");
    strcat(source, "})");
    JSValue function = eval(ctx, source, JS_EVAL_TYPE_GLOBAL);
    JSFunctionBytecode *b = function_bytecode(function);
    JSRuntime *rt = ctx->rt;
    size_t previous_limit = rt->malloc_ctx.malloc_state.malloc_limit;
    JS_ThrowTypeError(ctx, "pending IC exception");
    JS_SetMemoryLimit(rt, 0);
    CHECK(js_ic_feedback_prepare(rt, b) == NULL && js_ic_feedback(b) == NULL);
    JS_SetMemoryLimit(rt, previous_limit);
    JSValue exception = JS_GetException(ctx);
    const char *text = JS_ToCString(ctx, exception);
    CHECK(text && strstr(text, "pending IC exception"));
    JS_FreeCString(ctx, text);
    JS_FreeValue(ctx, exception);
    JSFeedbackVector *feedback = js_ic_feedback_prepare(rt, b);
    CHECK(feedback != NULL);
    JSICHandler handler = { .shape_id = 1, .key = get_u32(b->byte_code_buf + ic_site_pc(b,0) + 1),
                            .class_id = JS_CLASS_OBJECT, .kind = JS_IC_LOAD_FIELD };
    js_ic_feedback_record(rt, feedback->slots, &handler);
    handler.shape_id = 2;
    /* QuickJS can satisfy small allocations from an already allocated arena
     * despite a zero host-memory limit. Exhaust this exact block class first. */
    void *held[1024];
    size_t held_count = 0;
    JS_SetMemoryLimit(rt, 0);
    while (held_count < countof(held)) {
        void *block = js_malloc_rt(rt, JS_IC_MAX_POLYMORPHIC * sizeof(JSICHandler));
        if (!block)
            break;
        held[held_count++] = block;
    }
    CHECK(held_count < countof(held));
    js_ic_feedback_record(rt, feedback->slots, &handler);
    JS_SetMemoryLimit(rt, previous_limit);
    while (held_count)
        js_free_rt(rt, held[--held_count]);
    CHECK(feedback->slots[0].state == JS_IC_GENERIC);
    CHECK(feedback->slots[0].count == 0 && feedback->slots[0].polymorphic == NULL);
    JS_FreeValue(ctx, function);
}

int main(void)
{
    JSRuntime *rt = JS_NewRuntime();
    CHECK(rt);
    JSContext *ctx = JS_NewContext(rt);
    CHECK(ctx);
    check_directory(ctx);
    check_closure_sharing(ctx);
    check_state_and_keys(ctx);
    check_packed_guard(ctx);
    check_cleanup(ctx);
    check_serialization(ctx);
    check_oom(ctx);
    JS_FreeContext(ctx);
    JS_FreeRuntime(rt);
    printf("IC feedback: %u checks passed\n", checks);
    return 0;
}
