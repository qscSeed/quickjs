/* Shared engine fixtures. Include quickjs.c and define CHECK first. */
static JSValue eval(JSContext *ctx, const char *source)
{
    JSValue v=JS_Eval(ctx,source,strlen(source),"<ic-prototypes>",JS_EVAL_TYPE_GLOBAL);
    if(JS_IsException(v)) { JSValue e=JS_GetException(ctx); const char *s=JS_ToCString(ctx,e);fprintf(stderr,"%s\n",s?s:"exception");abort(); }
    return v;
}
static JSFunctionBytecode *bytecode(JSValue fn)
{
    CHECK(JS_IsObject(fn));CHECK(JS_VALUE_GET_OBJ(fn)->class_id==JS_CLASS_BYTECODE_FUNCTION);
    return JS_VALUE_GET_OBJ(fn)->u.func.function_bytecode;
}
static JSValue call(JSContext *ctx,JSValue fn,JSValue object)
{
    JSValue v=JS_Call(ctx,fn,JS_UNDEFINED,1,&object);
    CHECK(!JS_IsException(v));CHECK(ctx->rt->current_stack_frame==NULL);return v;
}
static int number(JSContext *ctx,JSValue value)
{
    int n=0;CHECK(!JS_IsException(value));CHECK(JS_ToInt32(ctx,&n,value)==0);JS_FreeValue(ctx,value);return n;
}
static void set(JSContext *ctx,JSValue object,const char *name,int n)
{ CHECK(JS_SetPropertyStr(ctx,object,name,JS_NewInt32(ctx,n))==1); }
static void get_is(JSContext *ctx,JSValue fn,JSValue root,int n)
{ CHECK(number(ctx,call(ctx,fn,root))==n); }
static void get_missing(JSContext *ctx,JSValue fn,JSValue root)
{ JSValue v=call(ctx,fn,root);CHECK(JS_IsUndefined(v));JS_FreeValue(ctx,v); }
static JSICHandler *handler(JSValue fn)
{
    JSFunctionBytecode *b=bytecode(fn);CHECK(js_ic_feedback(b)&&js_ic_feedback(b)->slot_count==1);
    CHECK(js_ic_feedback(b)->slots[0].state==JS_IC_MONOMORPHIC);
    CHECK(js_ic_feedback(b)->slots[0].count==1);return &js_ic_feedback(b)->slots[0].monomorphic;
}
static void prove_hit(JSContext *ctx,JSValue fn,JSValue root,JSObject *holder,JSAtom atom,int n)
{
    uint32_t *bucket=&holder->shape->hash_table[atom&holder->shape->prop_hash_mask],saved=*bucket;
    CHECK(saved);uint64_t misses=js_ic_test_named_misses[0];*bucket=0;
    JSValue v=JS_Call(ctx,fn,JS_UNDEFINED,1,&root);*bucket=saved;
    CHECK(!JS_IsException(v));CHECK(number(ctx,v)==n);CHECK(js_ic_test_named_misses[0]==misses);
}

