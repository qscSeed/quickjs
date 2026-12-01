/* Static site-density inventory for choosing feedback addressing. This tool
 * deserializes bytecode and visits its constant pools; it never executes it.
 * Like the directed IC tests, it needs the engine's private bytecode layout.
 * Build with the same configuration and support objects as test_ic_feedback. */
#include "../quickjs.c"

typedef struct ICInventory {
    uint64_t functions, functions_with_sites, code_bytes, code_bytes_with_sites;
    uint64_t sites, named_loads, keyed_loads, named_stores, keyed_stores;
    uint64_t feedback_bytes, dense32_bytes, dense16_bytes, oversized16_functions;
    uint32_t max_function_bytes, max_function_sites;
} ICInventory;

static void inventory_value(JSValueConst value, ICInventory *inventory)
{
    if (JS_VALUE_GET_TAG(value) == JS_TAG_MODULE) {
        JSModuleDef *module = JS_VALUE_GET_PTR(value);
        inventory_value(module->func_obj, inventory);
        return;
    }
    if (JS_VALUE_GET_TAG(value) != JS_TAG_FUNCTION_BYTECODE)
        return;
    JSFunctionBytecode *b = JS_VALUE_GET_PTR(value);
    uint32_t sites = 0;
    inventory->functions++;
    inventory->code_bytes += b->byte_code_len;
    if ((uint32_t)b->byte_code_len > inventory->max_function_bytes)
        inventory->max_function_bytes = b->byte_code_len;
    for (int pc = 0; pc < b->byte_code_len; ) {
        int op = b->byte_code_buf[pc];
        if (op >= OP_COUNT)
            abort();
        int size = short_opcode_info(op).size;
        if (!size || size > b->byte_code_len - pc)
            abort();
        switch (js_ic_opcode_kind(op)) {
        case JS_IC_LOAD_NAMED: inventory->named_loads++; sites++; break;
        case JS_IC_LOAD_KEYED: inventory->keyed_loads++; sites++; break;
        case JS_IC_STORE_NAMED: inventory->named_stores++; sites++; break;
        case JS_IC_STORE_KEYED: inventory->keyed_stores++; sites++; break;
        case JS_IC_NONE: break;
        }
        pc += size;
    }
    if (sites) {
        inventory->functions_with_sites++;
        inventory->code_bytes_with_sites += b->byte_code_len;
        inventory->sites += sites;
        inventory->feedback_bytes += sizeof(JSFeedbackVector) + sites * sizeof(JSICFeedbackSlot);
        inventory->dense32_bytes += b->byte_code_len * UINT64_C(4);
        inventory->dense16_bytes += b->byte_code_len * UINT64_C(2);
        inventory->oversized16_functions += sites >= UINT16_MAX;
        if (sites > inventory->max_function_sites)
            inventory->max_function_sites = sites;
    }
    for (int i = 0; i < b->cpool_count; i++)
        inventory_value(b->cpool[i], inventory);
}

int main(int argc, char **argv)
{
    JSRuntime *rt = JS_NewRuntime();
    JSContext *ctx = rt ? JS_NewContext(rt) : NULL;
    ICInventory inventory = {0};
    if (!ctx || argc < 2)
        return 1;
    for (int i = 1; i < argc; i++) {
        FILE *f = fopen(argv[i], "rb");
        if (!f || fseek(f, 0, SEEK_END))
            return 1;
        long size = ftell(f);
        if (size < 0 || fseek(f, 0, SEEK_SET))
            return 1;
        uint8_t *data = js_malloc_rt(rt, size ? (size_t)size : 1);
        if (!data || fread(data, 1, size, f) != (size_t)size)
            return 1;
        fclose(f);
        JSValue value = JS_ReadObject(ctx, data, size, JS_READ_OBJ_BYTECODE);
        js_free_rt(rt, data);
        if (JS_IsException(value)) {
            fprintf(stderr, "cannot read bytecode: %s\n", argv[i]);
            return 1;
        }
        inventory_value(value, &inventory);
        JS_FreeValue(ctx, value);
    }
#define REPORT(field) printf("\"" #field "\":%" PRIu64 ",", (uint64_t)inventory.field)
    putchar('{');
    REPORT(functions); REPORT(functions_with_sites);
    REPORT(code_bytes); REPORT(code_bytes_with_sites); REPORT(sites);
    REPORT(named_loads); REPORT(keyed_loads); REPORT(named_stores); REPORT(keyed_stores);
    REPORT(feedback_bytes); REPORT(dense32_bytes); REPORT(dense16_bytes);
    REPORT(oversized16_functions); REPORT(max_function_bytes); REPORT(max_function_sites);
    printf("\"opcode_count\":%u,\"handler_bytes\":%zu,\"slot_bytes\":%zu}\n",
           OP_COUNT, sizeof(JSICHandler), sizeof(JSICFeedbackSlot));
#undef REPORT
    JS_FreeContext(ctx);
    JS_FreeRuntime(rt);
    return 0;
}
