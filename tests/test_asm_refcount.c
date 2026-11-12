/* Destructor ordering, result ownership, range cleanup and closure slots.
 * Finalizers inspect C memory only; they never execute JS (the API forbids it).
 */
#include "../quickjs.c"

typedef struct Token {
    unsigned finalized;
    unsigned order;
    JSValue *watched_slot;
    int expected;
} Token;
static Token tokens[256];
static unsigned token_count, checks;
static unsigned finalization_order;
static JSClassID token_class;
#define CHECK(c) do { checks++; if (!(c)) { \
    fprintf(stderr, "refcount check failed at %d: %s\n", __LINE__, #c); abort(); \
} } while (0)

static void token_finalizer(JSRuntime *rt, JSValue value)
{
    Token *token = JS_GetOpaque(value, token_class);
    (void)rt;
    CHECK(token && token->finalized == 0);
    token->finalized++;
    token->order = ++finalization_order;
    if (token->watched_slot) {
        CHECK(JS_VALUE_GET_TAG(*token->watched_slot) == JS_TAG_INT);
        CHECK(JS_VALUE_GET_INT(*token->watched_slot) == token->expected);
    }
#if defined(__aarch64__)
    /* Legal AAPCS64 clobbers: a cold release must preserve live booleans. */
    __asm__ volatile("mov x10, #0x1234\nmov x11, #0x5678" ::: "x10", "x11");
#endif
}

static JSValue make_token(JSContext *ctx, JSValueConst this_value,
                          int argc, JSValueConst *argv)
{
    JSValue value = JS_NewObjectClass(ctx, token_class);
    (void)this_value; (void)argc; (void)argv;
    CHECK(!JS_IsException(value) && token_count < countof(tokens));
    JS_SetOpaque(value, &tokens[token_count++]);
    return value;
}

static JSValue make_holder(JSContext *ctx, JSValueConst this_value,
                           int argc, JSValueConst *argv)
{
    JSValue holder = JS_NewObject(ctx);
    CHECK(JS_SetPropertyStr(ctx, holder, "field",
                           make_token(ctx, JS_UNDEFINED, 0, NULL)) >= 0);
    (void)this_value; (void)argc; (void)argv;
    return holder;
}
static JSValue count_finalized(JSContext *ctx, JSValueConst this_value,
                               int argc, JSValueConst *argv)
{
    unsigned count = 0;
    for (unsigned i = 0; i < token_count; i++) count += tokens[i].finalized;
    return JS_NewInt32(ctx, count);
}

static JSValue evaluate(JSContext *ctx, const char *source)
{
    JSValue value = JS_Eval(ctx, source, strlen(source), "<asm-refcount>", JS_EVAL_TYPE_GLOBAL);
    if (JS_IsException(value)) {
        JSValue error = JS_GetException(ctx);
        const char *text = JS_ToCString(ctx, error);
        fprintf(stderr, "unexpected exception: %s\n", text ? text : "<error>");
        abort();
    }
    return value;
}

int main(void)
{
    JSRuntime *rt = JS_NewRuntime();
    JSContext *ctx = JS_NewContext(rt);
    JSValue global = JS_GetGlobalObject(ctx), object, array, value;
    JSProperty *property;
    JSClassDef cls = {.class_name = "AsmOwnedToken", .finalizer = token_finalizer};
    unsigned start, i;
    char source[4096];
    size_t pos;
    JS_NewClassID(&token_class);
    CHECK(JS_NewClass(rt, token_class, &cls) == 0);
    CHECK(JS_SetPropertyStr(ctx, global, "makeToken", JS_NewCFunction(ctx, make_token, "makeToken", 0)) >= 0);
    CHECK(JS_SetPropertyStr(ctx, global, "makeHolder", JS_NewCFunction(ctx, make_holder, "makeHolder", 0)) >= 0);
    CHECK(JS_SetPropertyStr(ctx, global, "countFinalized", JS_NewCFunction(ctx, count_finalized, "countFinalized", 0)) >= 0);

    object = JS_NewObject(ctx);
    CHECK(JS_SetPropertyStr(ctx, object, "field", make_token(ctx, JS_UNDEFINED, 0, NULL)) >= 0);
    JSAtom atom = JS_NewAtom(ctx, "field");
    CHECK(find_own_property(&property, JS_VALUE_GET_OBJ(object), atom) != NULL);
    tokens[0].watched_slot = &property->u.value;
    tokens[0].expected = 42;
    CHECK(JS_SetPropertyStr(ctx, global, "target", JS_DupValue(ctx, object)) >= 0);
    value = evaluate(ctx, "target.field = target.field; target.field = 42;");
    JS_FreeValue(ctx, value);
    CHECK(tokens[0].finalized == 1);
    tokens[0].watched_slot = NULL;
    JS_FreeAtom(ctx, atom);

    array = JS_NewArray(ctx);
    CHECK(JS_SetPropertyUint32(ctx, array, 0, make_token(ctx, JS_UNDEFINED, 0, NULL)) >= 0);
    tokens[1].watched_slot = JS_VALUE_GET_OBJ(array)->u.array.u.values;
    tokens[1].expected = 99;
    CHECK(JS_SetPropertyStr(ctx, global, "arrayTarget", JS_DupValue(ctx, array)) >= 0);
    value = evaluate(ctx, "arrayTarget[0] = arrayTarget[0]; arrayTarget[0] = 99;");
    JS_FreeValue(ctx, value);
    CHECK(tokens[1].finalized == 1);
    tokens[1].watched_slot = NULL;

    // A cached getter result can be the only owner of its returned token.
    // Exercise destruction of the old slot, the fresh receiver and the new
    // slot in order, including C finalizers clobbering live scratch registers.
    start = token_count;
    value = evaluate(ctx, "(function(f){[makeToken()][0]=f.fresh})"
                          "({get fresh(){return makeToken()}})");
    JS_FreeValue(ctx, value);
    CHECK(token_count == start + 2);
    CHECK(tokens[start].finalized == 1 && tokens[start + 1].finalized == 1);
    CHECK(tokens[start].order < tokens[start + 1].order);
    start = token_count;
    value = evaluate(ctx, "(function(f){[0][0]=f.fresh})"
                          "({get fresh(){return makeToken()}})");
    JS_FreeValue(ctx, value);
    CHECK(token_count == start + 1 && tokens[start].finalized == 1);
    start = token_count;
    value = evaluate(ctx, "(function(f){return !f.fresh})"
                          "({get fresh(){return makeToken()}})");
    CHECK(JS_IsBool(value) && JS_VALUE_GET_BOOL(value) == 0);
    CHECK(token_count == start + 1 && tokens[start].finalized == 1);
    JS_FreeValue(ctx, value);

    start = token_count;
    value = evaluate(ctx, "var applyArgs=[makeToken(),makeToken()];"
        "var finalizedBeforeApply=countFinalized();"
        "(function(a,b){applyArgs.length=0;a=b=undefined;"
        "if(countFinalized()!==finalizedBeforeApply)throw Error('early apply release')})"
        ".apply(null,applyArgs);true");
    JS_FreeValue(ctx, value);
    CHECK(token_count == start + 2 && tokens[start].finalized == 1 && tokens[start + 1].finalized == 1);
    CHECK(tokens[start].order < tokens[start + 1].order);

    start = token_count;
    value = evaluate(ctx, "makeHolder().field");
    CHECK(token_count == start + 1 && tokens[start].finalized == 0);
    JS_FreeValue(ctx, value);
    CHECK(tokens[start].finalized == 1);

    start = token_count;
    value = evaluate(ctx, "[makeToken()][0]");
    CHECK(token_count == start + 1 && tokens[start].finalized == 0);
    JS_FreeValue(ctx, value);
    CHECK(tokens[start].finalized == 1);
    value = evaluate(ctx, "({}).absent");
    CHECK(JS_IsUndefined(value));
    JS_FreeValue(ctx, value);

    start = token_count;
    value = evaluate(ctx, "(function(){let old=makeToken();old=42;return old;})()");
    CHECK(JS_VALUE_GET_INT(value) == 42 && token_count == start + 1);
    CHECK(tokens[start].finalized == 1);
    JS_FreeValue(ctx, value);

    const char *comparisons[] = {
        "makeToken()==null", "null==makeToken()", "makeToken()!=null",
        "undefined!=makeToken()", "makeToken()===null",
        "makeToken()!==undefined", "makeToken()===makeToken()",
        "(function(t){return t===t;})(makeToken())",
        "('x'+countFinalized())===makeToken()",
        "makeToken()===('x'+countFinalized())",
        "('x'+countFinalized())!==makeToken()",
        "makeToken()!==('x'+countFinalized())"
    };
    const int expected[] = {0,0,1,1,0,1,0,1,0,0,1,1};
    for (unsigned j=0;j<countof(comparisons);j++) {
        start=token_count;
        value=evaluate(ctx,comparisons[j]);
        CHECK(JS_IsBool(value) && JS_ToBool(ctx,value)==expected[j]);
        JS_FreeValue(ctx,value);
        CHECK(token_count>start);
        for (i=start;i<token_count;i++) CHECK(tokens[i].finalized==1);
        if (token_count==start+2) CHECK(tokens[start].order<tokens[start+1].order);
    }
    JSValue html=JS_NewObject(ctx);
    JS_VALUE_GET_OBJ(html)->is_HTMLDDA=1;
    CHECK(JS_SetPropertyStr(ctx,global,"html",html)>=0);
    value=evaluate(ctx,"html==null && undefined==html && html!=({}) && html===html && html!==null && !html");
    CHECK(JS_ToBool(ctx,value)==1);
    JS_FreeValue(ctx,value);

    start = token_count;
    pos = snprintf(source, sizeof(source), "(function(){return 1;})(");
    for (i = 0; i < 48; i++)
        pos += snprintf(source + pos, sizeof(source) - pos, "%smakeToken()", i ? "," : "");
    snprintf(source + pos, sizeof(source) - pos, ");");
    value = evaluate(ctx, source);
    CHECK(JS_VALUE_GET_INT(value) == 1 && token_count == start + 48);
    JS_FreeValue(ctx, value);
    for (i = start; i < token_count; i++) CHECK(tokens[i].finalized == 1);

    // Compact calls must destroy their last callee owner before releasing
    // argument owners, while protecting a result aliased to the last argument.
    // Arrow/proxy and bound-C callees have no prototype cycle to delay release.
    for (unsigned flavor = 0; flavor < 3; flavor++) {
        for (unsigned argc = 0; argc <= 3; argc++) {
            const char *returned = argc == 0 ? "17" : argc == 1 ? "a" : argc == 2 ? "b" : "c";
            char callee[256];
            if (flavor == 0)
                snprintf(callee, sizeof(callee), "(a,b,c)=>%s", returned);
            else if (flavor == 1)
                snprintf(callee, sizeof(callee), "Boolean.bind(null)");
            else
                snprintf(callee, sizeof(callee), "new Proxy((a,b,c)=>%s,{})", returned);
            start = token_count;
            pos = snprintf(source, sizeof(source), "(Object.assign(%s,{marker:makeToken()}))(", callee);
            for (i = 0; i < argc; i++)
                pos += snprintf(source + pos, sizeof(source) - pos, "%smakeToken()", i ? "," : "");
            snprintf(source + pos, sizeof(source) - pos, ");");
            value = evaluate(ctx, source);
            CHECK(token_count == start + argc + 1);
            CHECK(tokens[start].finalized == 1);
            for (i = 0; i < argc; i++) {
                int result_owner = flavor != 1 && i + 1 == argc;
                CHECK(tokens[start + i + 1].finalized == !result_owner);
            }
            if (argc && flavor != 1) CHECK(JS_IsObject(value));
            JS_FreeValue(ctx, value);
            for (i = start; i < token_count; i++) CHECK(tokens[i].finalized == 1);
            for (i = start + 1; i < token_count; i++) CHECK(tokens[i - 1].order < tokens[i].order);
        }
    }

    value = evaluate(ctx,
        "var closed = (function(a){let b=2,c=3,d=4;"
        "function get(){return a+b+c+d;}"
        "function set(v){a=v;b=v+1;c=v+2;d=v+3;}"
        "if(get()!==10)throw Error('attached'); set(5);"
        "if(get()!==26)throw Error('attached write'); return {get,set};})(1);"
        "closed.set(9); if(closed.get()!==42)throw Error('closed');"
        "let ref; {ref=()=>tdz; let caught=false;"
        "try{ref();}catch(e){caught=e instanceof ReferenceError;}"
        "if(!caught)throw Error('tdz'); let tdz=17;"
        "if(ref()!==17)throw Error('initialized');} true;");
    CHECK(JS_ToBool(ctx, value) == 1);
    JS_FreeValue(ctx, value);
    JS_FreeValue(ctx, array);
    JS_FreeValue(ctx, object);
    JS_FreeValue(ctx, global);
    JS_FreeContext(ctx);
    JS_FreeRuntime(rt);
    printf("asm ownership: %u checks passed (%s)\n", checks, JS_GetInterpreterBackend());
    return 0;
}
