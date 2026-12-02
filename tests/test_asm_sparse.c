/* Numeric descriptor access on non-fast arrays: real C-boundary avoidance,
 * collisions, mutation, receiver-preserving bytecodes and owner callbacks. */
#define CONFIG_ASM_TYPED_STORE_TEST 1
#include "../quickjs.c"
static unsigned checks, finalized;
#define CHECK(x)                                                                              \
    do {                                                                                      \
        checks++;                                                                             \
        if (!(x)) {                                                                           \
            fprintf(stderr, "sparse array %d: %s\n", __LINE__, #x);                           \
            abort();                                                                          \
        }                                                                                     \
    } while (0)
static JSValue eval(JSContext *ctx, const char *src)
{
    JSValue r = JS_Eval(ctx, src, strlen(src), "<sparse>", JS_EVAL_TYPE_GLOBAL);
    CHECK(!JS_IsException(r));
    return r;
}
static JSValue call(JSContext *ctx, JSValue fn, JSValue a, JSValue k, JSValue v)
{
    JSValue args[] = {a, k, v};
    return JS_Call(ctx, fn, JS_UNDEFINED, 3, args);
}
static int number(JSContext *ctx, JSValue v)
{
    int n;
    CHECK(!JS_IsException(v) && JS_ToInt32(ctx, &n, v) == 0);
    JS_FreeValue(ctx, v);
    return n;
}
static unsigned get_calls(void)
{
#ifdef CONFIG_ASM_AARCH64
    return js_asm_test_get_key_calls;
#else
    return 0;
#endif
}
static unsigned set_calls(void)
{
#ifdef CONFIG_ASM_AARCH64
    return js_asm_test_set_key_calls;
#else
    return 0;
#endif
}
static void no_calls(unsigned r, unsigned w)
{
    CHECK(get_calls() == r && set_calls() == w);
}
static JSValue sparse(JSContext *ctx)
{
    JSValue a = JS_NewArray(ctx);
    CHECK(!JS_IsException(a));
    CHECK(JS_DefinePropertyValue(ctx, a, __JS_AtomFromUInt32(7), JS_NewInt32(ctx, 42),
                                 JS_PROP_WRITABLE | JS_PROP_CONFIGURABLE) == 1);
    CHECK(!JS_VALUE_GET_OBJ(a)->fast_array);
    return a;
}
static void data(JSContext *ctx)
{
    JSValue a = sparse(ctx), get = eval(ctx, "(function(a,k){return a[k]})"),
            put = eval(ctx, "(function(a,k,v){'use strict';a[k]=v;})");
    for (unsigned i = 0; i < 16; i++)
        CHECK(JS_SetPropertyUint32(ctx, a, i * 64 + 7, JS_NewInt32(ctx, 100 + i)) == 1);
    JSShape *sh = JS_VALUE_GET_OBJ(a)->shape;
    CHECK((__JS_AtomFromUInt32(7) & sh->prop_hash_mask) ==
          (__JS_AtomFromUInt32(71) & sh->prop_hash_mask));
    unsigned r = get_calls(), w = set_calls();
    for (unsigned i = 0; i < 16; i++) {
        JSValue k = JS_NewInt32(ctx, i * 64 + 7);
        CHECK(number(ctx, call(ctx, get, a, k, JS_UNDEFINED)) == 100 + (int)i);
        JSValue v = call(ctx, put, a, k, JS_NewInt32(ctx, 200 + i));
        CHECK(!JS_IsException(v));
        JS_FreeValue(ctx, v);
        CHECK(number(ctx, call(ctx, get, a, k, JS_UNDEFINED)) == 200 + (int)i);
    }
    no_calls(r, w);
    CHECK(JS_DeleteProperty(ctx, a, __JS_AtomFromUInt32(71), 0) == 1);
    CHECK(JS_SetPropertyUint32(ctx, a, 71, JS_NewInt32(ctx, 17)) == 1);
    JS_RunGC(ctx->rt);
    CHECK(number(ctx, call(ctx, get, a, JS_NewInt32(ctx, 71), JS_UNDEFINED)) == 17);
    no_calls(r, w);
    JSValue compound = eval(ctx, "(function(a,k){return a[k]+=3;})"),
            post = eval(ctx, "(function(a,k){return a[k]++;})");
    CHECK(number(ctx, call(ctx, compound, a, JS_NewInt32(ctx, 7), JS_UNDEFINED)) == 203);
    CHECK(number(ctx, call(ctx, post, a, JS_NewInt32(ctx, 7), JS_UNDEFINED)) == 203);
    CHECK(number(ctx, call(ctx, get, a, JS_NewInt32(ctx, 7), JS_UNDEFINED)) == 204);
    no_calls(r, w);
    JSValue method = eval(ctx, "(function(a,k){return a[k]();})");
    CHECK(JS_SetPropertyStr(ctx, a, "marker", JS_NewInt32(ctx, 81)) == 1);
    CHECK(JS_SetPropertyUint32(ctx, a, 71, eval(ctx, "(function(){return this.marker;})")) ==
          1);
    CHECK(number(ctx, call(ctx, method, a, JS_NewInt32(ctx, 71), JS_UNDEFINED)) == 81);
    no_calls(r, w);
    /* One bytecode site alternates between both proven slot representations. */
    JSValue dense = JS_NewArray(ctx);
    for (unsigned i = 0; i < 16; i++)
        CHECK(JS_SetPropertyUint32(ctx, dense, i, JS_NewInt32(ctx, i)) == 1);
    CHECK(JS_VALUE_GET_OBJ(dense)->fast_array);
    for (unsigned i = 0; i < 16; i++) {
        JSValue target = i & 1 ? dense : a;
        JSValue result = call(ctx, put, target, JS_NewInt32(ctx, 7), JS_NewInt32(ctx, 300 + i));
        CHECK(!JS_IsException(result));
        JS_FreeValue(ctx, result);
        CHECK(number(ctx, call(ctx, get, target, JS_NewInt32(ctx, 7), JS_UNDEFINED)) == 300 + (int)i);
    }
    no_calls(r, w);
    JS_FreeValue(ctx, dense);
    int seen[3] = {0};
    JSValue functions[] = {get, compound, method};
    for (unsigned i = 0; i < 3; i++) {
        JSFunctionBytecode *b = JS_VALUE_GET_OBJ(functions[i])->u.func.function_bytecode;
        for (int pc = 0; pc < b->byte_code_len;) {
            int op = b->byte_code_buf[pc];
            if (op == OP_get_array_el)
                seen[0]++;
            if (op == OP_get_array_el2)
                seen[1]++;
            if (op == OP_get_array_el3)
                seen[2]++;
            pc += short_opcode_info(op).size;
        }
    }
    CHECK(seen[0] && seen[1] && seen[2]);
    JS_FreeValue(ctx, method);
    JS_FreeValue(ctx, post);
    JS_FreeValue(ctx, compound);
    JS_FreeValue(ctx, get);
    JS_FreeValue(ctx, put);
    JS_FreeValue(ctx, a);
}
static JSContext *watch_ctx;
static JSValue watch_array;
static int observe, observed;
static JSClassID token_class;
static void finalize(JSRuntime *rt, JSValue v)
{
    (void)rt;
    (void)v;
    finalized++;
    if (observe)
        observed = number(watch_ctx, JS_GetPropertyUint32(watch_ctx, watch_array, 7));
}
static void owners(JSContext *ctx)
{
    JS_NewClassID(&token_class);
    JSClassDef def = {"SparseToken", .finalizer = finalize};
    CHECK(JS_NewClass(ctx->rt, token_class, &def) == 0);
    JSValue a = sparse(ctx), get = eval(ctx, "(function(a,k){return a[k]})"),
            put = eval(ctx, "(function(a,k,v){a[k]=v;})"),
            token = JS_NewObjectClass(ctx, token_class);
    CHECK(JS_SetPropertyUint32(ctx, a, 7, JS_DupValue(ctx, token)) == 1);
    CHECK(js_rc(JS_VALUE_GET_OBJ(token))->ref_count == 2);
    unsigned r = get_calls(), w = set_calls(), before = finalized;
    JSValue v = call(ctx, put, a, JS_NewInt32(ctx, 7), token);
    CHECK(!JS_IsException(v));
    JS_FreeValue(ctx, v);
    CHECK(js_rc(JS_VALUE_GET_OBJ(token))->ref_count == 2);
    no_calls(r, w);
    JS_FreeValue(ctx, token);
    watch_ctx = ctx;
    watch_array = a;
    observe = 1;
    v = call(ctx, put, a, JS_NewInt32(ctx, 7), JS_NewInt32(ctx, 123));
    CHECK(!JS_IsException(v));
    JS_FreeValue(ctx, v);
    observe = 0;
    CHECK(finalized == before + 1 && observed == 123);
    no_calls(r, w);
    token = JS_NewObjectClass(ctx, token_class);
    CHECK(JS_SetPropertyUint32(ctx, a, 7, token) == 1);
    v = call(ctx, get, a, JS_NewInt32(ctx, 7), JS_UNDEFINED);
    CHECK(JS_IsObject(v));
    JS_FreeValue(ctx, a);
    CHECK(js_rc(JS_VALUE_GET_OBJ(v))->ref_count == 1 && finalized == before + 1);
    JS_FreeValue(ctx, v);
    CHECK(finalized == before + 2);
    no_calls(r, w);
    JS_FreeValue(ctx, get);
    JS_FreeValue(ctx, put);
}
static void fallback(JSContext *ctx)
{
    JSValue a = sparse(ctx), get = eval(ctx, "(function(a,k){return a[k]})"),
            put = eval(ctx, "(function(a,k,v){'use strict';a[k]=v;})");
    CHECK(JS_SetPropertyStr(ctx, a, "marker", JS_NewInt32(ctx, 10)) == 1);
    JSValue getter = eval(ctx, "(function(){return this.marker+5;})"),
            setter = eval(ctx, "(function(v){this.marker=v+1;})");
    CHECK(JS_DefineProperty(ctx, a, __JS_AtomFromUInt32(7), JS_UNDEFINED, getter, setter,
                            JS_PROP_HAS_GET | JS_PROP_HAS_SET | JS_PROP_HAS_CONFIGURABLE |
                                JS_PROP_CONFIGURABLE) == 1);
    unsigned r = get_calls(), w = set_calls();
    (void)r;
    (void)w;
    CHECK(number(ctx, call(ctx, get, a, JS_NewInt32(ctx, 7), JS_UNDEFINED)) == 15);
    JSValue v = call(ctx, put, a, JS_NewInt32(ctx, 7), JS_NewInt32(ctx, 20));
    CHECK(!JS_IsException(v));
    JS_FreeValue(ctx, v);
    CHECK(number(ctx, JS_GetPropertyStr(ctx, a, "marker")) == 21);
#ifdef CONFIG_ASM_AARCH64
    CHECK(get_calls() == r + 1 && set_calls() == w + 1);
#endif
    CHECK(JS_DeleteProperty(ctx, a, __JS_AtomFromUInt32(7), 0) == 1);
    JSValue proto = JS_NewObjectProto(ctx, JS_NULL);
    CHECK(JS_SetPropertyUint32(ctx, proto, 7, JS_NewInt32(ctx, 61)) == 1);
    CHECK(JS_SetPrototype(ctx, a, proto) == 1);
    CHECK(number(ctx, call(ctx, get, a, JS_NewInt32(ctx, 7), JS_UNDEFINED)) == 61);
    CHECK(JS_DefineProperty(ctx, proto, __JS_AtomFromUInt32(7), JS_UNDEFINED, getter, setter,
                            JS_PROP_HAS_GET | JS_PROP_HAS_SET | JS_PROP_HAS_CONFIGURABLE |
                                JS_PROP_CONFIGURABLE) == 1);
    CHECK(number(ctx, call(ctx, get, a, JS_NewInt32(ctx, 7), JS_UNDEFINED)) == 26);
    v = call(ctx, put, a, JS_NewInt32(ctx, 7), JS_NewInt32(ctx, 30));
    CHECK(!JS_IsException(v));
    JS_FreeValue(ctx, v);
    CHECK(number(ctx, JS_GetPropertyStr(ctx, a, "marker")) == 31);
    CHECK(JS_DefinePropertyValue(ctx, a, __JS_AtomFromUInt32(7), JS_NewInt32(ctx, 5),
                                 JS_PROP_CONFIGURABLE) == 1);
    v = call(ctx, put, a, JS_NewInt32(ctx, 7), JS_NewInt32(ctx, 99));
    CHECK(JS_IsException(v));
    v = JS_GetException(ctx);
    CHECK(JS_IsError(ctx, v));
    JS_FreeValue(ctx, v);
    CHECK(number(ctx, call(ctx, get, a, JS_NewInt32(ctx, 7), JS_UNDEFINED)) == 5);
    CHECK(JS_SetPropertyStr(ctx, a, "-1", JS_NewInt32(ctx, 19)) == 1);
    CHECK(number(ctx, call(ctx, get, a, JS_NewInt32(ctx, -1), JS_UNDEFINED)) == 19);
    JSValue key = eval(ctx, "({[Symbol.toPrimitive](){globalThis.keyConversions=(globalThis."
                            "keyConversions||0)+1;return '7';}})");
    CHECK(number(ctx, call(ctx, get, a, key, JS_UNDEFINED)) == 5);
    CHECK(number(ctx, eval(ctx, "keyConversions")) == 1);
    JS_FreeValue(ctx, key);
    JS_FreeValue(ctx, getter);
    JS_FreeValue(ctx, setter);
    JS_FreeValue(ctx, proto);
    JS_FreeValue(ctx, a);
    JS_FreeValue(ctx, get);
    JS_FreeValue(ctx, put);
}
int main(void)
{
    JSRuntime *rt = JS_NewRuntime();
    CHECK(rt);
    JS_SetMaxStackSize(rt, 8 * 1024 * 1024);
    JSContext *ctx = JS_NewContext(rt);
    CHECK(ctx);
    data(ctx);
    owners(ctx);
    fallback(ctx);
    JS_FreeContext(ctx);
    JS_FreeRuntime(rt);
    printf("sparse arrays: %u checks passed\n", checks);
    return 0;
}
