/* Differential descriptor/ownership checks for the native define_field helper. */
#define CONFIG_ASM_DEFINE_PLAIN_TEST 1
#include "../quickjs.c"
#if !defined(CONFIG_ASM_AARCH64)
int main(void) { puts("native AArch64-only check skipped"); return 0; }
#else
static unsigned checks;
#define CHECK(c) do { checks++; if (!(c)) { fprintf(stderr,"define check %d: %s\n",__LINE__,#c); abort(); } } while(0)
static JSClassID token_class;
typedef struct { unsigned freed; JSValue *slot; JSValue expected; } Token;
static void finalize(JSRuntime *rt, JSValue value)
{
    Token *t = JS_GetOpaque(value, token_class);
    (void)rt;
    CHECK(t && !t->freed); t->freed++;
    if (t->slot) {
        CHECK(JS_VALUE_GET_TAG(*t->slot) == JS_VALUE_GET_TAG(t->expected));
        CHECK(JS_VALUE_GET_PTR(*t->slot) == JS_VALUE_GET_PTR(t->expected));
    }
}
static JSValue token(JSContext *ctx, Token *t)
{
    JSValue v = JS_NewObjectClass(ctx, token_class);
    CHECK(!JS_IsException(v)); JS_SetOpaque(v,t); return v;
}
static int native_define(JSContext *ctx, JSValue obj, JSAtom atom, JSValue value)
{
    static const uint8_t pc;
    JSFunctionBytecode b = {0}; JSStackFrame sf = {0}; JSAsmState s = {0};
    b.realm = ctx; s.b = &b; s.sf = &sf; s.pc = &pc;
    int ret = js_asm_rt_define(&s,obj,atom,value);
    CHECK(sf.cur_pc == &pc);
    return ret;
}
static void ownership(JSRuntime *rt)
{
    JSClassDef cls = {.class_name="DefineOwnedToken", .finalizer=finalize};
    JS_NewClassID(&token_class); CHECK(JS_NewClass(rt,token_class,&cls)==0);
    JSContext *ctx = JS_NewContext(rt); CHECK(ctx);
    JSAtom atom = JS_NewAtom(ctx,"owned"); CHECK(atom);
    JSValue obj = JS_NewObject(ctx); Token a={0},b={0},c={0};
    JSValue first=token(ctx,&a);
    CHECK(native_define(ctx,obj,atom,first)==TRUE && a.freed==0);
    CHECK(js_rc(JS_VALUE_GET_OBJ(first))->ref_count==1);
    CHECK(native_define(ctx,obj,atom,JS_DupValue(ctx,first))==TRUE && a.freed==0);
    CHECK(js_rc(JS_VALUE_GET_OBJ(first))->ref_count==1);
    JSProperty *pr; CHECK(find_own_property(&pr,JS_VALUE_GET_OBJ(obj),atom));
    JSValue second=token(ctx,&b); a.slot=&pr->u.value; a.expected=first;
    CHECK(native_define(ctx,obj,atom,second)==TRUE && a.freed==1 && b.freed==0);
    CHECK(js_rc(JS_VALUE_GET_OBJ(second))->ref_count==1);
    a.slot=NULL; JS_FreeValue(ctx,obj); CHECK(b.freed==1);
    obj=JS_NewObject(ctx);
    /* Small allocations may use an existing arena despite the memory limit.
     * Fill a large property buffer to force an actual realloc on insertion. */
    JSObject *p=JS_VALUE_GET_OBJ(obj);
    for (unsigned i=0; p->shape->prop_count<64 ||
                       p->shape->prop_count!=p->shape->prop_size; i++) {
        CHECK(i<10000);
        CHECK(JS_SetPropertyUint32(ctx,obj,i,JS_NewInt32(ctx,i))>=0);
    }
    JSValue failed=token(ctx,&c);
    JS_SetMemoryLimit(rt,0);
    int ret=native_define(ctx,obj,atom,failed);
    JS_SetMemoryLimit(rt,(size_t)-1);
    CHECK(ret<0 && c.freed==1);
    JSValue exception=JS_GetException(ctx); JS_FreeValue(ctx,exception);
    CHECK(!find_own_property(&pr,JS_VALUE_GET_OBJ(obj),atom));
    CHECK(native_define(ctx,obj,atom,JS_NewInt32(ctx,81))==TRUE);
    JS_FreeValue(ctx,obj); JS_FreeAtom(ctx,atom); JS_FreeContext(ctx);
}
static JSValue define(JSContext *ctx, JSValueConst receiver, int argc,
                      JSValueConst *argv, int oracle)
{
    JSAtom atom = JS_ValueToAtom(ctx, argv[1]);
    if (!atom) return JS_EXCEPTION;
    JSValue value = JS_DupValue(ctx, argv[2]);
    JSFunctionBytecode b = {0}; JSStackFrame sf = {0}; JSAsmState s = {0};
    b.realm = ctx; s.b = &b; s.sf = &sf;
    int ret = oracle ? JS_DefinePropertyValue(ctx, argv[0], atom, value,
                                             JS_PROP_C_W_E | JS_PROP_THROW)
                     : js_asm_rt_define(&s, argv[0], atom, value);
    JS_FreeAtom(ctx, atom);
    return ret < 0 ? JS_EXCEPTION : JS_NewBool(ctx, ret);
}
static char *execute(JSRuntime *rt, const char *source, int oracle)
{
    JSContext *ctx = JS_NewContext(rt); CHECK(ctx);
    JSValue global = JS_GetGlobalObject(ctx);
    JS_SetPropertyStr(ctx, global, "define", JS_NewCFunctionMagic(ctx, define,
                      "define", 3, JS_CFUNC_generic_magic, oracle));
    JSValue v = JS_Eval(ctx, source, strlen(source), "<define-differential>", JS_EVAL_TYPE_GLOBAL);
    if (JS_IsException(v)) {
        JSValue e = JS_GetException(ctx); const char *m = JS_ToCString(ctx,e);
        fprintf(stderr,"%s\n",m ? m : "exception"); abort();
    }
    const char *s = JS_ToCString(ctx,v); CHECK(s); char *copy = js_strdup(ctx,s); CHECK(copy);
    JS_FreeCString(ctx,s); JS_FreeValue(ctx,v); JS_FreeValue(ctx,global);
    CHECK(rt->current_stack_frame == NULL); JS_FreeContext(ctx); return copy;
}
int main(void)
{
    JSRuntime *rt = JS_NewRuntime(); CHECK(rt); JS_SetMaxStackSize(rt,8*1024*1024);
    const char *source =
    "(()=>{let out=[], calls=0;"
    "function snap(o,k){let d=Object.getOwnPropertyDescriptor(o,k);return !d?null:[d.configurable,d.enumerable,d.writable,typeof d.value,String(d.value),typeof d.get,typeof d.set]}"
    "function trial(o,k,v){let e=null,r=null;try{r=define(o,k,v)}catch(x){e=[x.name,x.message]}out.push([r,e,snap(o,k),Reflect.ownKeys(o).map(String)])}"
    "let values=[0,-0,NaN,3.5,'abc',undefined,null,true,{},[1,2],123n,Symbol('v')];"
    "for(let mask=0;mask<8;mask++)for(let ext=0;ext<2;ext++)for(let accessor=0;accessor<2;accessor++)for(let v of values){"
    "let o={};let d={configurable:!!(mask&1),enumerable:!!(mask&4)};"
    "if(accessor){d.get=()=>{calls++;return 12};d.set=()=>{calls++}}else{d.value={old:1};d.writable=!!(mask&2)}"
    "Object.defineProperty(o,'x',d);if(!ext)Object.preventExtensions(o);trial(o,'x',v)}"
    "for(let ext=0;ext<2;ext++)for(let v of values){let o={};if(!ext)Object.preventExtensions(o);trial(o,'new',v)}"
    "for(let k of ['0','4294967294','4294967295','__proto__',Symbol('key')]){let o={};trial(o,k,{v:1});trial(o,k,17)}"
    "for(let o of [[],new String('abc'),new Uint8Array(3),function(){},Object.create(null)]){trial(o,'extra',42);trial(o,'0',17)}"
    "let logs=[];let p=new Proxy({}, {defineProperty(t,k,d){logs.push([String(k),d.writable,d.enumerable,d.configurable]);return Reflect.defineProperty(t,k,d)}});trial(p,'x',23);out.push(logs);"
    "for(let result of [false,'throw']){let p=new Proxy({}, {defineProperty(){if(result==='throw')throw new RangeError('marker');return false}});trial(p,'x',31)}"
    "let proto=new Proxy({}, {set(){throw Error('setter used')},get(){throw Error('getter used')}});trial(Object.create(proto),'x',9);"
    "trial(Object.freeze({x:3}),'x',3);trial(Object.seal({x:3}),'new',5);"
    "trial(Object.prototype,'0',13);out.push([Object.getPrototypeOf([])[0]]);delete Object.prototype[0];"
    "define(globalThis,'__define_diff',41);out.push(__define_diff);delete globalThis.__define_diff;"
    "for(let o of [null,undefined,1,'a',true,Symbol('o')]){try{define(o,'x',{})}catch(e){out.push([e.name,e.message])}}"
    "out.push(calls);return JSON.stringify(out)})()";
    char *expected = execute(rt, source, 1), *actual = execute(rt, source, 0);
    CHECK(!strcmp(expected,actual)); js_free_rt(rt,expected); js_free_rt(rt,actual);
    ownership(rt);
    CHECK(js_asm_test_define_plain[2] > 0);
    if (QJS_ASM_DEFINE_PLAIN) {
        CHECK(js_asm_test_define_plain[0] > 0);
        CHECK(js_asm_test_define_plain[1] > 0);
    } else {
        CHECK(js_asm_test_define_plain[0] == 0);
        CHECK(js_asm_test_define_plain[1] == 0);
    }
    JS_FreeRuntime(rt);
    printf("define differential: %u checks, add=%llu replace=%llu generic=%llu (active=%d)\n",checks,
           (unsigned long long)js_asm_test_define_plain[0],
           (unsigned long long)js_asm_test_define_plain[1],
           (unsigned long long)js_asm_test_define_plain[2],QJS_ASM_DEFINE_PLAIN);
    return 0;
}
#endif
