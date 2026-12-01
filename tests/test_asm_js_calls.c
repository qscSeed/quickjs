/* Exercise assembly-owned frames and count accidental ordinary JS fallbacks.
 * Include the core so the test can inspect private call counters and frames. */
#define CONFIG_ASM_CALL_TEST 1
#include "../quickjs.c"

static unsigned checks, polls;
static unsigned native_entries;
static JSContext *native_realm;
#define CHECK(c) do { checks++; if (!(c)) { \
    fprintf(stderr, "JS call check failed at %d: %s\n", __LINE__, #c); abort(); \
} } while (0)

static void eval_int(JSContext *ctx, const char *source, int expected)
{
    JSValue result = JS_Eval(ctx, source, strlen(source), "<direct-js-call>",
                             JS_EVAL_TYPE_GLOBAL);
    if (JS_IsException(result)) {
        JSValue error = JS_GetException(ctx);
        const char *text = JS_ToCString(ctx, error);
        fprintf(stderr, "unexpected exception: %s\n", text ? text : "?");
        abort();
    }
    int actual;
    int status = JS_ToInt32(ctx, &actual, result);
    if (status || actual != expected)
        fprintf(stderr, "evaluation got %d, expected %d: %s\n", actual, expected, source);
    CHECK(status == 0 && actual == expected);
    JS_FreeValue(ctx, result);
    CHECK(ctx->rt->current_stack_frame == NULL);
    CHECK(js_asm_test_c_bytecode_calls == 0);
}
static int on_interrupt(JSRuntime *rt, void *opaque)
{
    (void)rt; (void)opaque;
    polls++;
    return 0;
}
static int abort_interrupt(JSRuntime *rt, void *opaque)
{
    (void)rt; (void)opaque;
    polls++;
    return 1;
}
static JSValue native_probe(JSContext *ctx, JSValueConst receiver,
                            int argc, JSValueConst *argv)
{
    native_entries++;
    CHECK(ctx == native_realm);
    JSStackFrame *sf = ctx->rt->current_stack_frame;
    CHECK(sf && JS_VALUE_GET_OBJ(sf->cur_func)->class_id == JS_CLASS_C_FUNCTION);
    CHECK(sf->prev_frame && JS_VALUE_GET_OBJ(sf->prev_frame->cur_func)->class_id == JS_CLASS_BYTECODE_FUNCTION);
    for (int i = argc; i < 3; i++) CHECK(JS_IsUndefined(argv[i]));
    int n;
    CHECK(JS_ToInt32(ctx, &n, argv[0]) == 0);
    return JS_NewInt32(ctx, n + argc + (JS_IsObject(receiver) ? 10 : 0));
}
static JSValue native_data(JSContext *ctx, JSValueConst receiver,
                           int argc, JSValueConst *argv, int magic, JSValue *data)
{
    CHECK(ctx == native_realm && argc == 1 && JS_IsUndefined(argv[1]));
    int n, d;
    CHECK(JS_ToInt32(ctx, &n, argv[0]) == 0 && JS_ToInt32(ctx, &d, data[0]) == 0);
    return JS_NewInt32(ctx, n + d + magic);
}
static JSValue native_reenter(JSContext *ctx, JSValueConst receiver,
                              int argc, JSValueConst *argv)
{
    JSStackFrame *sf = ctx->rt->current_stack_frame;
    JSValue result = JS_Call(ctx, argv[0], JS_UNDEFINED, 0, NULL);
    CHECK(ctx->rt->current_stack_frame == sf);
    return result;
}
static JSValue native_apply_probe(JSContext *ctx, JSValueConst receiver,
                                  int argc, JSValueConst *argv)
{
    CHECK(ctx == native_realm && argc == 1);
    CHECK(JS_IsUndefined(argv[1]) && JS_IsUndefined(argv[2]));
    JSStackFrame *sf = ctx->rt->current_stack_frame;
    CHECK(sf && sf->prev_frame && sf->prev_frame->prev_frame);
    JSObject *apply = JS_VALUE_GET_OBJ(sf->prev_frame->cur_func);
    CHECK(apply->class_id == JS_CLASS_C_FUNCTION &&
          apply->u.cfunc.c_function.generic_magic == js_function_apply);
    CHECK(JS_VALUE_GET_OBJ(sf->prev_frame->prev_frame->cur_func)->class_id == JS_CLASS_BYTECODE_FUNCTION);
    int value;
    CHECK(JS_ToInt32(ctx, &value, argv[0]) == 0);
    return JS_NewInt32(ctx, value + argc);
}
static JSValue native_arm_interrupt(JSContext *ctx, JSValueConst receiver,
                                    int argc, JSValueConst *argv)
{
    ctx->interrupt_counter = 1;
    return JS_UNDEFINED;
}
static JSValue native_arm_constructor(JSContext *ctx, JSValueConst receiver,
                                      int argc, JSValueConst *argv)
{
    int count;
    CHECK(JS_ToInt32(ctx, &count, argv[0]) == 0);
    ctx->interrupt_counter = count;
    return JS_UNDEFINED;
}
static void test_tail(JSContext *ctx, const char *source, int method, int expected)
{
    JSValue fn = JS_Eval(ctx, source, strlen(source), "<direct-tail>", JS_EVAL_TYPE_GLOBAL);
    CHECK(!JS_IsException(fn));
    JSFunctionBytecode *b = JS_VALUE_GET_OBJ(fn)->u.func.function_bytecode;
    int found = 0;
    for (int pc = 0; pc < b->byte_code_len;) {
        int op = b->byte_code_buf[pc];
        if (op == (method ? OP_call_method : OP_call)) {
            b->byte_code_buf[pc] = method ? OP_tail_call_method : OP_tail_call;
            found++;
        } else if (op == (method ? OP_tail_call_method : OP_tail_call)) {
            found++;
        }
        pc += short_opcode_info(op).size;
    }
    CHECK(found == 1);
    JSValue result = JS_Call(ctx, fn, JS_UNDEFINED, 0, NULL);
    int actual;
    CHECK(!JS_IsException(result) && JS_ToInt32(ctx, &actual, result) == 0 && actual == expected);
    JS_FreeValue(ctx, result);
    JS_FreeValue(ctx, fn);
    CHECK(ctx->rt->current_stack_frame == NULL && js_asm_test_c_bytecode_calls == 0);
}
int main(void)
{
    JSRuntime *rt = JS_NewRuntime();
    JSContext *ctx = JS_NewContext(rt);
    CHECK(rt && ctx);
    eval_int(ctx, "function f0(){return 7} function f1(a){return a}"
        "function f2(a,b){return a+b} function f3(a,b,c){return a+b+c}"
        "function f4(a,b,c,d){return a+b+c+d}"
        "f0()+f1(1)+f2(1,2)+f3(1,2,3)+f4(1,2,3,4)", 27);
    eval_int(ctx, "function missing(a,b,c){return a===4 && b===undefined && "
        "c===undefined && arguments.length===1} missing(4)", 1);
    eval_int(ctx, "function mapped(a,b){arguments[0]=9; return a+b} mapped(1,2)", 11);
    eval_int(ctx, "function extra(a){return arguments.length+arguments[3]} extra(1,2,3,4)", 8);
    eval_int(ctx, "var holder={n:3,f:function(a,b){return this.n+(a||0)+(b||0)}};"
        "holder.f()+holder.f(4)+holder.f(4,5)", 22);
    eval_int(ctx, "function rec(n){return n?rec(n-1)+1:0} rec(400)", 400);
    eval_int(ctx, "function outer(a,b){var x=3; return function(){return ++x+a+(b||0)}}"
        "var captured=outer(5); captured()+captured()", 19);
    eval_int(ctx, "function evalframe(a){var b=4; return eval('a+b')} evalframe(3)", 7);
    eval_int(ctx, "function fail(){throw new Error('direct-boom')}"
        "function middle(){return fail()} var caught=0;"
        "try{middle()}catch(e){caught=e.stack.includes('middle')&&e.stack.includes('fail')}"
        "caught", 1);
    eval_int(ctx, "var order=0; function fin(){try{return f0()}finally{order=5}}"
        "fin()+order", 12);
    // Expiry must invoke the interrupt service, never the C bytecode-call entry.
    JS_SetInterruptHandler(rt, on_interrupt, NULL);
    ctx->interrupt_counter = 1;
    eval_int(ctx, "f0()", 7);
    CHECK(polls > 0);
    eval_int(ctx, "var total=0; for(var i=0;i<30000;i++) total+=f0(); total", 210000);
    JS_SetInterruptHandler(rt, NULL, NULL);
    // Base constructors enter an assembly-owned child and retain new.target.
    unsigned constructor_entries = js_asm_test_base_constructor_entries;
    eval_int(ctx, "function AsmCtor(a,b){this.x=a;this.target=new.target;this.n=arguments.length}"
        "var asmObject=new AsmCtor(17);"
        "(asmObject.x===17 && asmObject.target===AsmCtor && asmObject.n===1)", 1);
    CHECK(js_asm_test_base_constructor_entries > constructor_entries);
    CHECK(js_asm_test_c_base_constructors == 0);
    eval_int(ctx, "function CtorFail(){throw Error('ctor')}; var ctorCaught=0;"
        "try{new CtorFail()}catch(e){ctorCaught=e.message==='ctor'} ctorCaught", 1);
    eval_int(ctx, "function CtorRecurse(n){this.next=n?new CtorRecurse(n-1):null}"
        "var ctorOverflow=0;try{new CtorRecurse(100000)}catch(e){ctorOverflow=e instanceof InternalError}"
        "ctorOverflow", 1);
    eval_int(ctx, "new AsmCtor(19).x", 19);
    // Cross-realm globals/this and caller frame restoration.
    JSContext *other = JS_NewContext(rt);
    JSValue fn = JS_Eval(other, "globalThis.realmNumber=31; (function(){return this.realmNumber})",
                        strlen("globalThis.realmNumber=31; (function(){return this.realmNumber})"),
                        "<other-realm>", JS_EVAL_TYPE_GLOBAL);
    CHECK(!JS_IsException(fn));
    JSValue global = JS_GetGlobalObject(ctx);
    CHECK(JS_SetPropertyStr(ctx, global, "foreignFunction", fn) > 0);
    JS_FreeValue(ctx, global);
    eval_int(ctx, "foreignFunction()", 31);
    fn = JS_Eval(other, "(function ForeignCtor(a){this.answer=a+realmNumber;this.target=new.target})",
                 strlen("(function ForeignCtor(a){this.answer=a+realmNumber;this.target=new.target})"),
                 "<foreign-constructor>", JS_EVAL_TYPE_GLOBAL);
    CHECK(!JS_IsException(fn));
    global = JS_GetGlobalObject(ctx);
    CHECK(JS_SetPropertyStr(ctx, global, "ForeignCtor", fn) > 0);
    JS_FreeValue(ctx, global);
    eval_int(ctx, "var foreignObject=new ForeignCtor(5);"
             "foreignObject.answer===36 && foreignObject.target===ForeignCtor && "
             "Object.getPrototypeOf(foreignObject)===ForeignCtor.prototype", 1);
    // An overflowing child must unwind through catches and restore current_frame.
    JS_SetMaxStackSize(rt, 256 * 1024);
    eval_int(ctx, "var overflowCaught=0; try{rec(100000)}catch(e){"
        "overflowCaught=e instanceof InternalError} overflowCaught", 1);
    eval_int(ctx, "holder.f(2,3)", 8);
    test_tail(ctx, "(function(){return f4(1,2,3,4)})", 0, 10);
    test_tail(ctx, "(function(){return holder.f(2,3)})", 1, 8);
    // Native calls must retain padding, receiver, realm and reentry rules.
    JS_SetMaxStackSize(rt, 1024 * 1024);
    native_realm = ctx;
    global = JS_GetGlobalObject(ctx);
    JS_SetPropertyStr(ctx, global, "nativeProbe", JS_NewCFunction(ctx, native_probe, "nativeProbe", 3));
    JS_SetPropertyStr(ctx, global, "nativeReenter", JS_NewCFunction(ctx, native_reenter, "nativeReenter", 1));
    JS_SetPropertyStr(ctx, global, "nativeApplyProbe", JS_NewCFunction(ctx, native_apply_probe, "nativeApplyProbe", 3));
    JS_SetPropertyStr(ctx, global, "foreignApplyProbe", JS_NewCFunction(other, native_apply_probe, "foreignApplyProbe", 3));
    JS_SetPropertyStr(ctx, global, "nativeArmInterrupt", JS_NewCFunction(ctx, native_arm_interrupt, "nativeArmInterrupt", 0));
    JS_SetPropertyStr(ctx, global, "nativeArmConstructor", JS_NewCFunction(ctx, native_arm_constructor, "nativeArmConstructor", 1));
    JS_SetPropertyStr(ctx, global, "foreignNative", JS_NewCFunction(other, native_probe, "foreignNative", 3));
    JSValue data = JS_NewInt32(ctx, 11);
    JS_SetPropertyStr(ctx, global, "foreignData", JS_NewCFunctionData(other, native_data, 2, 7, 1, &data));
    JS_FreeValue(ctx, global);
    eval_int(ctx, "nativeProbe(4)", 5);
    eval_int(ctx, "({f:nativeProbe}).f(4,5,6)", 17);
    eval_int(ctx, "nativeReenter(function(){return holder.f(2,3)})", 8);
    unsigned small_apply_calls = js_asm_test_small_apply_calls;
    eval_int(ctx, "nativeApplyProbe.apply(null,[4])", 5);
    eval_int(ctx, "nativeReenter.apply(null,[function(){return holder.f(2,3)}])", 8);
    eval_int(ctx, "foreignFunction.apply(null,[])", 31);
    eval_int(ctx, "Math.max.apply(null,[7,11])", 11);
    CHECK(js_asm_test_small_apply_calls >= small_apply_calls + 4);
#if defined(CONFIG_ASM_AARCH64) && !defined(DUMP_LEAKS)
    unsigned saved[JS_ASM_BUILTIN_PUSH + 1];
    /* API-created functions use the same entry registry as lazy stdlib properties.
       Mark the alias HTMLDDA to check callable semantics with that flag. */
    JSCFunctionType root_fn = { .f_f = sqrt };
    JSValue root_alias = JS_NewCFunction2(ctx, root_fn.generic, "unrelatedName",
                                          1, JS_CFUNC_f_f, 0);
    CHECK(!JS_IsException(root_alias));
    JS_SetIsHTMLDDA(ctx, root_alias);
    CHECK(JS_VALUE_GET_OBJ(root_alias)->class_id == JS_CLASS_IR_BUILTIN);
    CHECK(JS_VALUE_GET_OBJ(root_alias)->u.cfunc.ir_entry == JS_ASM_BUILTIN_SQRT);
    CHECK(JS_IsCFunction(ctx, root_alias, root_fn.generic, 0));
    CHECK(JS_VALUE_GET_OBJ(root_alias)->u.cfunc.ir_function == qjs_bc_resume_native_builtin_sqrt);
    CHECK(JS_IsFunction(ctx, root_alias));
    CHECK(JS_GetFunctionRealm(ctx, root_alias) == ctx);
    JSValue foreign_root = JS_NewCFunction2(other, root_fn.generic, "foreignRoot",
                                             1, JS_CFUNC_f_f, 0);
    CHECK(JS_GetFunctionRealm(ctx, foreign_root) == other);
    JSValue root_arg = JS_NewInt32(ctx, 49);
    JSValue root_result = JS_Call(ctx, foreign_root, JS_UNDEFINED, 1, &root_arg);
    CHECK(JS_VALUE_GET_TAG(root_result) == JS_TAG_INT && JS_VALUE_GET_INT(root_result) == 7);
    JS_FreeValue(ctx, root_result);
    JSValue invalid_arg = JS_Eval(ctx, "Symbol()", 8, "<symbol>", JS_EVAL_TYPE_GLOBAL);
    root_result = JS_Call(ctx, foreign_root, JS_UNDEFINED, 1, &invalid_arg);
    CHECK(JS_IsException(root_result));
    JSValue root_error = JS_GetException(ctx);
    CHECK(JS_GetFunctionRealm(ctx, foreign_root) == other);
    JS_FreeValue(ctx, root_error);
    JS_FreeValue(ctx, invalid_arg);
    JS_FreeValue(ctx, foreign_root);
    global = JS_GetGlobalObject(ctx);
    JS_SetPropertyStr(ctx, global, "rootAlias", root_alias);
    JS_FreeValue(ctx, global);
    eval_int(ctx, "var leafArray=[1,2,3]; leafArray.pop()", 3);
    ctx->interrupt_counter = 1000;
    memcpy(saved, js_asm_test_builtin_misses, sizeof(saved));
    eval_int(ctx, "'Z'.charCodeAt(0) + Math.imul(2,3) + Math.sqrt(9) + leafArray.push(4)", 102);
    eval_int(ctx, "rootAlias(64) + (typeof rootAlias === 'undefined') + (rootAlias == null)", 10);
    eval_int(ctx, "var leafImul = Math.imul, leafSqrt = Math.sqrt;"
                  "leafImul(-6, 7) + leafSqrt(9)", -39);
    test_tail(ctx, "(function(){return Math.imul(-6,7)})", 1, -42);
    test_tail(ctx, "(function(){return 'abc'.charCodeAt(1)})", 1, 98);
    CHECK(memcmp(saved, js_asm_test_builtin_misses, sizeof(saved)) == 0);
    unsigned grows_before = js_asm_test_builtin_grows;
    eval_int(ctx, "'Z'.charCodeAt(0.5) + Math.imul('2',3) + Math.sqrt('9') + leafArray.push(5,6)", 104);
    CHECK(js_asm_test_builtin_misses[JS_ASM_BUILTIN_CHAR_CODE_AT] == saved[JS_ASM_BUILTIN_CHAR_CODE_AT]);
    CHECK(js_asm_test_builtin_misses[JS_ASM_BUILTIN_PUSH] == saved[JS_ASM_BUILTIN_PUSH]);
    CHECK(js_asm_test_builtin_misses[JS_ASM_BUILTIN_IMUL] == saved[JS_ASM_BUILTIN_IMUL] + 1);
    CHECK(js_asm_test_builtin_misses[JS_ASM_BUILTIN_SQRT] == saved[JS_ASM_BUILTIN_SQRT] + 1);
    CHECK(js_asm_test_builtin_grows > grows_before);
    memcpy(saved, js_asm_test_builtin_misses, sizeof(saved));
    eval_int(ctx, "var ropeLeft='ab'.repeat(512), ropeRight='中'.repeat(1024);"
        "var fastRope=ropeLeft+ropeRight;", 0);
    global = JS_GetGlobalObject(ctx);
    JSValue checked_rope = JS_GetPropertyStr(ctx, global, "fastRope");
    CHECK(JS_VALUE_GET_TAG(checked_rope) == JS_TAG_STRING_ROPE);
    JS_FreeValue(ctx, checked_rope);
    JS_FreeValue(ctx, global);
    eval_int(ctx, "fastRope.charCodeAt(1024)===20013 && fastRope.charCodeAt(1023)===98 && "
        "'Z'.charCodeAt()===90 && 'Z'.charCodeAt(NaN)===90 && "
        "Math.imul()===0 && Math.imul(3.9,-4.1)===-12 && "
        "Math.imul(2**64+4096,1)===4096 && Math.imul(Infinity,1)===0 && "
        "Math.sqrt(true)===1 && Number.isNaN(Math.sqrt()) && "
        "Math.sqrt(16,9,8)===4 && Math.imul(3,4,5)===12 && leafArray.push()===5", 1);
    CHECK(memcmp(saved, js_asm_test_builtin_misses, sizeof(saved)) == 0);
    /* A failed growth must neither append nor acquire argument owners. */
    eval_int(ctx, "var oomArray=[], oomValue={};"
        "function growUnderLimit(){return oomArray.push(oomValue)}", 0);
    global = JS_GetGlobalObject(ctx);
    JSValue grow_fn = JS_GetPropertyStr(ctx, global, "growUnderLimit");
    JSValue grow_owner = JS_GetPropertyStr(ctx, global, "oomValue");
    JSValue grow_array = JS_GetPropertyStr(ctx, global, "oomArray");
    JSObject *grow_object = JS_VALUE_GET_OBJ(grow_array);
    /* Small arena blocks can be served without consulting the heap limit.
       Fill a backing store beyond the arena cutoff to force a real realloc. */
    for (uint32_t i = 0; i < 128; i++)
        CHECK(JS_SetPropertyUint32(ctx, grow_array, i, JS_UNDEFINED) > 0);
    while (grow_object->u.array.count < grow_object->u.array.u1.size)
        CHECK(JS_SetPropertyUint32(ctx, grow_array, grow_object->u.array.count, JS_UNDEFINED) > 0);
    uint32_t grow_length = grow_object->u.array.count;
    int grow_refs = js_rc(JS_VALUE_GET_PTR(grow_owner))->ref_count;
    size_t saved_limit = rt->malloc_ctx.malloc_state.malloc_limit;
    grows_before = js_asm_test_builtin_grows;
    JS_SetMemoryLimit(rt, 0);
    JSValue grow_result = JS_Call(ctx, grow_fn, JS_UNDEFINED, 0, NULL);
    JS_SetMemoryLimit(rt, saved_limit);
    CHECK(JS_IsException(grow_result));
    CHECK(js_asm_test_builtin_grows == grows_before + 1);
    CHECK(js_rc(JS_VALUE_GET_PTR(grow_owner))->ref_count == grow_refs);
    JS_FreeValue(ctx, JS_GetException(ctx));
    eval_int(ctx, "oomArray.length", grow_length);
    /* GC can execute at the allocation boundary; operands remain rooted. */
    size_t saved_gc_threshold = rt->malloc_gc_threshold;
    JS_SetGCThreshold(rt, 0);
    grow_result = JS_Call(ctx, grow_fn, JS_UNDEFINED, 0, NULL);
    JS_SetGCThreshold(rt, saved_gc_threshold);
    CHECK(JS_VALUE_GET_TAG(grow_result) == JS_TAG_INT && JS_VALUE_GET_INT(grow_result) == grow_length + 1);
    JS_FreeValue(ctx, grow_result);
    eval_int(ctx, "oomArray[oomArray.length-1]===oomValue", 1);
    JS_FreeValue(ctx, grow_array);
    JS_FreeValue(ctx, grow_owner);
    JS_FreeValue(ctx, grow_fn);
    JS_FreeValue(ctx, global);
#endif
    native_realm = other;
    eval_int(ctx, "foreignApplyProbe.apply(null,[4])", 5);
    native_realm = ctx;
    eval_int(ctx, "Math.sqrt(81)+Math.atan2(0,1)+parseInt('12',10)", 21);
    eval_int(ctx, "var nativeErrors=0;try{WeakMap()}catch(e){nativeErrors+=e instanceof TypeError}"
        "try{nativeReenter(function(){throw Error('callback')})}catch(e){nativeErrors+=e.message==='callback'}"
        "try{(3)()}catch(e){nativeErrors+=e instanceof TypeError} nativeErrors", 3);
    eval_int(ctx, "nativeProbe.bind(null,4)()+new Proxy(nativeProbe,{})(4)", 10);
    native_realm = other;
    eval_int(ctx, "foreignNative(4)", 5);
    native_realm = ctx; // C-function-data keeps the caller's realm in the original engine.
    eval_int(ctx, "foreignData(4)+nativeProbe(4)", 27);
    test_tail(ctx, "(function(){return nativeProbe(4,5,6,7)})", 0, 8);
    test_tail(ctx, "(function(){return ({f:nativeProbe}).f(4,5,6,7)})", 1, 18);
    unsigned entries_before_interrupt = native_entries;
    JS_SetInterruptHandler(rt, abort_interrupt, NULL);
    ctx->interrupt_counter = 1000;
    JSValue interrupted = JS_Eval(ctx, "nativeArmInterrupt();nativeProbe(4)",
        strlen("nativeArmInterrupt();nativeProbe(4)"), "<native-interrupt>", JS_EVAL_TYPE_GLOBAL);
    CHECK(JS_IsException(interrupted) && native_entries == entries_before_interrupt);
    JS_FreeValue(ctx, JS_GetException(ctx));
    CHECK(rt->current_stack_frame == NULL);
    JS_SetInterruptHandler(rt, NULL, NULL);
#if defined(CONFIG_ASM_AARCH64) && !defined(DUMP_LEAKS)
    /* Leave spare capacity so the same push would succeed in IR with a hot tick. */
    eval_int(ctx, "leafArray.pop(); var beforeInterruptedPush = leafArray.length; 1", 1);
    JS_SetInterruptHandler(rt, abort_interrupt, NULL);
    ctx->interrupt_counter = 1000;
    const char *interrupted_push = "nativeArmInterrupt(); leafArray.push(7)";
    interrupted = JS_Eval(ctx, interrupted_push, strlen(interrupted_push), "<builtin-interrupt>", JS_EVAL_TYPE_GLOBAL);
    CHECK(JS_IsException(interrupted));
    JS_FreeValue(ctx, JS_GetException(ctx));
    JS_SetInterruptHandler(rt, NULL, NULL);
    eval_int(ctx, "leafArray.length === beforeInterruptedPush", 1);
#endif
    // Both constructor polls must abort before the body; the second happens
    // after allocating the separately owned receiver, which must be released.
    for (int count = 1; count <= 2; count++) {
        char source[256];
        snprintf(source, sizeof(source), "var ctorBody=0; function ArmedCtor(){ctorBody++}"
                 "nativeArmConstructor(%d); new ArmedCtor()", count);
        ctx->interrupt_counter = 10000;
        JS_SetInterruptHandler(rt, abort_interrupt, NULL);
        unsigned old_polls = polls;
        JSValue result = JS_Eval(ctx, source, strlen(source), "<ctor-interrupt>", JS_EVAL_TYPE_GLOBAL);
        CHECK(JS_IsException(result) && polls == old_polls + 1);
        JS_FreeValue(ctx, JS_GetException(ctx));
        CHECK(rt->current_stack_frame == NULL);
        JS_SetInterruptHandler(rt, NULL, NULL);
        eval_int(ctx, "ctorBody", 0);
        eval_int(ctx, "new AsmCtor(23).x", 23);
    }
    // A user prototype getter may reenter JS while preparing a base receiver.
    ctx->interrupt_counter = 10000;
    JS_SetInterruptHandler(rt, abort_interrupt, NULL);
    const char *getter_source = "ctorBody=0; class ArmedDerived extends ArmedCtor {}"
        "var armedTarget=new Proxy(ArmedDerived,{get(t,k,r){var v=Reflect.get(t,k,r);"
        "if(k==='prototype')nativeArmConstructor(1);return v}});new armedTarget()";
    unsigned old_polls = polls;
    interrupted = JS_Eval(ctx, getter_source, strlen(getter_source),
                          "<ctor-getter-interrupt>", JS_EVAL_TYPE_GLOBAL);
    CHECK(JS_IsException(interrupted) && polls == old_polls + 1);
    JS_FreeValue(ctx, JS_GetException(ctx));
    CHECK(rt->current_stack_frame == NULL);
    JS_SetInterruptHandler(rt, NULL, NULL);
    eval_int(ctx, "ctorBody", 0);
    CHECK(js_asm_test_c_base_constructors == 0);
    JS_FreeContext(other);
    JS_FreeContext(ctx);
    JS_FreeRuntime(rt);
    printf("asm JS calls: %u checks, C ordinary-bytecode fallbacks=%u, polls=%u, "
           "base constructors=%u, C base-constructor fallbacks=%u\n",
           checks, js_asm_test_c_bytecode_calls, polls,
           js_asm_test_base_constructor_entries, js_asm_test_c_base_constructors);
    return 0;
}
