/* Layout identities must survive actual mutation patterns, including changes
 * which preserve the shape address and GC/allocator reuse of old addresses. */
#include "../quickjs.c"

static unsigned checks, reused_addresses;
#define CHECK(c) do { checks++; if (!(c)) { \
    fprintf(stderr, "IC shape check %d: %s\n", __LINE__, #c); abort(); \
} } while (0)

static uint64_t identity(JSValue value)
{
    return JS_VALUE_GET_OBJ(value)->shape->ic_shape_id;
}

static void set(JSContext *ctx, JSValue object, const char *key, int value)
{
    CHECK(JS_SetPropertyStr(ctx, object, key, JS_NewInt32(ctx, value)) == 1);
}

static JSValue eval(JSContext *ctx, const char *source)
{
    JSValue value = JS_Eval(ctx, source, strlen(source), "<ic-shapes>", JS_EVAL_TYPE_GLOBAL);
    CHECK(!JS_IsException(value));
    return value;
}

static void check_mutations(JSContext *ctx)
{
    JSValue a = JS_NewObject(ctx), b = JS_NewObject(ctx);
    CHECK(!JS_IsException(a) && !JS_IsException(b));
    set(ctx, a, "answer", 1);
    set(ctx, b, "answer", 2);
    CHECK(JS_VALUE_GET_OBJ(a)->shape == JS_VALUE_GET_OBJ(b)->shape);
    uint64_t shared_id = identity(a);
    CHECK(shared_id != 0 && identity(b) == shared_id);
    set(ctx, a, "answer", 3);
    CHECK(identity(a) == shared_id); /* a value is not a layout */
    set(ctx, a, "extra", 4);
    CHECK(identity(a) != shared_id && identity(b) == shared_id);
    JSShape *in_place = JS_VALUE_GET_OBJ(a)->shape;
    uint64_t old = identity(a);
    CHECK(JS_DefinePropertyValueStr(ctx, a, "answer", JS_NewInt32(ctx, 5),
                                   JS_PROP_WRITABLE | JS_PROP_ENUMERABLE) == 1);
    CHECK(JS_VALUE_GET_OBJ(a)->shape == in_place);
    CHECK(identity(a) != old && identity(b) == shared_id);
    old = identity(a);
    JSAtom absent = JS_NewAtom(ctx, "absent");
    CHECK(JS_DeleteProperty(ctx, a, absent, 0) == 1);
    JS_FreeAtom(ctx, absent);
    CHECK(identity(a) == old);
    JSAtom extra = JS_NewAtom(ctx, "extra");
    CHECK(JS_DeleteProperty(ctx, a, extra, JS_PROP_THROW) == 1);
    JS_FreeAtom(ctx, extra);
    CHECK(identity(a) != old);
    old = identity(a);
    set(ctx, a, "extra", 6);
    CHECK(identity(a) != old);
    JSValue proto = JS_NewObject(ctx);
    old = identity(a);
    CHECK(JS_SetPrototype(ctx, a, proto) == 1);
    CHECK(identity(a) != old);
    old = identity(a);
    CHECK(JS_SetPrototype(ctx, a, proto) == 1);
    CHECK(identity(a) == old); /* a no-op must not needlessly invalidate */
    JS_FreeValue(ctx, proto);
    JS_FreeValue(ctx, a);
    JS_FreeValue(ctx, b);
}

static void check_compaction(JSContext *ctx)
{
    JSValue object = JS_NewObjectProto(ctx, JS_NULL);
    for (unsigned i = 0; i < 32; i++) {
        char name[32];
        snprintf(name, sizeof(name), "field%u", i);
        uint64_t previous = identity(object);
        set(ctx, object, name, i);
        CHECK(identity(object) != previous);
    }
    JSObject *p = JS_VALUE_GET_OBJ(object);
    JSAtom target = JS_NewAtom(ctx, "field31");
    JSProperty *value;
    JSShapeProperty *descriptor = find_own_property(&value, p, target);
    CHECK(descriptor);
    ptrdiff_t old_index = descriptor - get_shape_prop(p->shape);
    uint64_t old_id = identity(object);
    for (unsigned i = 0; i < 20; i++) {
        char name[32];
        snprintf(name, sizeof(name), "field%u", i);
        JSAtom atom = JS_NewAtom(ctx, name);
        CHECK(JS_DeleteProperty(ctx, object, atom, JS_PROP_THROW) == 1);
        JS_FreeAtom(ctx, atom);
    }
    descriptor = find_own_property(&value, p, target);
    CHECK(descriptor && JS_VALUE_GET_INT(value->u.value) == 31);
    CHECK(descriptor - get_shape_prop(p->shape) < old_index);
    CHECK(identity(object) != old_id);
    JS_FreeAtom(ctx, target);
    JS_FreeValue(ctx, object);
}

static void check_descriptors(JSContext *ctx)
{
    JSValue object = JS_NewObject(ctx);
    set(ctx, object, "value", 1);
    JSAtom atom = JS_NewAtom(ctx, "value");
    uint64_t old = identity(object);
    JSValue getter = eval(ctx, "(function(){return 2;})");
    CHECK(JS_DefinePropertyGetSet(ctx, object, atom, getter, JS_UNDEFINED,
                                 JS_PROP_CONFIGURABLE | JS_PROP_ENUMERABLE) == 1);
    CHECK(identity(object) != old);
    old = identity(object);
    getter = eval(ctx, "(function(){return 3;})");
    CHECK(JS_DefinePropertyGetSet(ctx, object, atom, getter, JS_UNDEFINED,
                                 JS_PROP_CONFIGURABLE | JS_PROP_ENUMERABLE) == 1);
    CHECK(identity(object) == old); /* hit handlers must reload actual getters */
    JSValue result = JS_GetProperty(ctx, object, atom);
    CHECK(JS_IsNumber(result) && JS_VALUE_GET_INT(result) == 3);
    JS_FreeValue(ctx, result);
    CHECK(JS_DefinePropertyValue(ctx, object, atom, JS_NewInt32(ctx, 4), JS_PROP_C_W_E) == 1);
    CHECK(identity(object) != old);
    old = identity(object);
    CHECK(JS_DefinePropertyValue(ctx, object, atom, JS_NewInt32(ctx, 4),
                                 JS_PROP_CONFIGURABLE | JS_PROP_ENUMERABLE) == 1);
    CHECK(identity(object) != old);
    JS_FreeAtom(ctx, atom);
    JS_FreeValue(ctx, object);

    JSValue constructor = eval(ctx, "(function Constructor(){})");
    JSProperty *property;
    JSShapeProperty *descriptor = find_own_property(&property, JS_VALUE_GET_OBJ(constructor), JS_ATOM_prototype);
    CHECK(descriptor && (descriptor->flags & JS_PROP_TMASK) == JS_PROP_AUTOINIT);
    old = identity(constructor);
    result = JS_GetProperty(ctx, constructor, JS_ATOM_prototype);
    CHECK(!JS_IsException(result) && JS_IsObject(result));
    CHECK(identity(constructor) != old);
    JS_FreeValue(ctx, result);
    JS_FreeValue(ctx, constructor);
}

static void check_global_declaration(JSContext *ctx)
{
    JSValue global = JS_GetGlobalObject(ctx);
    JSValue getter = eval(ctx, "(function(){return 1;})");
    JSAtom atom = JS_NewAtom(ctx, "icGlobalShapeCheck");
    CHECK(JS_DefinePropertyGetSet(ctx, global, atom, getter, JS_UNDEFINED,
                                 JS_PROP_CONFIGURABLE | JS_PROP_ENUMERABLE) == 1);
    uint64_t old = identity(global);
    JSValue result = eval(ctx, "function icGlobalShapeCheck(){return 17;} icGlobalShapeCheck();");
    CHECK(JS_IsNumber(result) && JS_VALUE_GET_INT(result) == 17);
    CHECK(identity(global) != old);
    JS_FreeValue(ctx, result);
    JS_FreeAtom(ctx, atom);
    JS_FreeValue(ctx, global);
}

static void check_reuse(JSContext *ctx)
{
    JSShape *previous = NULL;
    uint64_t previous_id = 0;
    for (unsigned i = 0; i < 256; i++) {
        JSValue object = JS_NewObjectProto(ctx, JS_NULL);
        set(ctx, object, "reusedLayout", 1);
        JSAtom atom = JS_NewAtom(ctx, "reusedLayout");
        CHECK(JS_DeleteProperty(ctx, object, atom, 0) == 1);
        JS_FreeAtom(ctx, atom);
        JSShape *shape = JS_VALUE_GET_OBJ(object)->shape;
        CHECK(shape->ic_shape_id > previous_id);
        if (shape == previous)
            reused_addresses++;
        previous = shape;
        previous_id = shape->ic_shape_id;
        JS_FreeValue(ctx, object);
        if (!(i % 16))
            JS_RunGC(ctx->rt);
    }
}

static void check_overflow(JSContext *ctx)
{
    JSValue object = JS_NewObjectProto(ctx, JS_NULL);
    ctx->rt->ic_shape_counter = UINT64_MAX - 1;
    CHECK(js_ic_new_shape_id(ctx->rt) == UINT64_MAX);
    set(ctx, object, "overflow-layout-identity", 1);
    CHECK(identity(object) == 0);
    CHECK(js_ic_new_shape_id(ctx->rt) == 0);
    CHECK(ctx->rt->ic_shape_counter == UINT64_MAX);
    JS_FreeValue(ctx, object);
}

int main(void)
{
    JSRuntime *rt = JS_NewRuntime();
    CHECK(rt);
    JSContext *ctx = JS_NewContext(rt);
    CHECK(ctx);
    check_mutations(ctx);
    check_compaction(ctx);
    check_descriptors(ctx);
    check_global_declaration(ctx);
    check_reuse(ctx);
    check_overflow(ctx);
    JS_FreeContext(ctx);
    JS_FreeRuntime(rt);
    printf("IC layouts: %u checks passed, %u reused shape addresses\n", checks, reused_addresses);
    return 0;
}
