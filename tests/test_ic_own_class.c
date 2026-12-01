/* Own data slots precede class-specific hooks in the C interpreter. Distinct
 * classes share a physical shape; prove real own hits after warming each class.
 * Restore that bucket before assertions, further JS work or destruction. */
#define CONFIG_IC_TEST 1
#include "../quickjs.c"
static unsigned checks, reads, writes;
#define CHECK(c) do { checks++; if (!(c)) { \
    fprintf(stderr,"own class IC check %d: %s\n",__LINE__,#c);abort(); \
} } while (0)
static JSValue trap_get(JSContext *ctx, JSValueConst object, JSAtom atom,
                        JSValueConst receiver)
{ reads++; return JS_NewInt32(ctx,999); }
static int trap_set(JSContext *ctx, JSValueConst object, JSAtom atom,
                    JSValueConst value, JSValueConst receiver, int flags)
{ writes++; return TRUE; }
static JSClassExoticMethods exotic={.get_property=trap_get,.set_property=trap_set};
static JSValue eval(JSContext *ctx,const char *source)
{
    JSValue v=JS_Eval(ctx,source,strlen(source),"<ic-own-class>",JS_EVAL_TYPE_GLOBAL);
    CHECK(!JS_IsException(v));return v;
}
static int integer(JSContext *ctx,JSValue value)
{
    int n;CHECK(!JS_IsException(value));CHECK(JS_ToInt32(ctx,&n,value)==0);
    JS_FreeValue(ctx,value);CHECK(ctx->rt->current_stack_frame==NULL);return n;
}
static JSValue invoke(JSContext *ctx,JSValue fn,JSValue object,JSValue key,int n)
{ JSValue args[]={object,key,JS_NewInt32(ctx,n)};return JS_Call(ctx,fn,JS_UNDEFINED,3,args); }

static void own(JSContext *ctx,JSClassID custom,BOOL keyed,BOOL store)
{
    JSAtom atom=JS_NewAtom(ctx,"value");JSValue key=JS_AtomToValue(ctx,atom);
    JSValue a=JS_NewObjectProto(ctx,JS_NULL),b=JS_NewObjectProtoClass(ctx,JS_NULL,custom);
    CHECK(JS_DefinePropertyValue(ctx,a,atom,JS_NewInt32(ctx,31),JS_PROP_C_W_E)==1);
    CHECK(JS_DefinePropertyValue(ctx,b,atom,JS_NewInt32(ctx,32),JS_PROP_C_W_E)==1);
    JSObject *pa=JS_VALUE_GET_OBJ(a),*pb=JS_VALUE_GET_OBJ(b);
    CHECK(pa->class_id!=pb->class_id);CHECK(pb->is_exotic);
    CHECK(pa->shape==pb->shape);CHECK(pa->shape->ic_shape_id!=0);
    CHECK(integer(ctx,JS_GetProperty(ctx,b,atom))==32);CHECK(reads==0);
    CHECK(JS_SetProperty(ctx,b,atom,JS_NewInt32(ctx,33))==1);CHECK(writes==0);
    CHECK(JS_PreventExtensions(ctx,b)==1);
    CHECK(pa->shape==pb->shape);CHECK(!pb->extensible);
    const char *source=store ? (keyed ?
        "(function(o,k,v){'use strict';o[k]=v;return v;})" :
        "(function(o,k,v){'use strict';o.value=v;return v;})") : (keyed ?
        "(function(o,k){return o[k];})" : "(function(o){return o.value;})");
    JSValue fn=eval(ctx,source);
    CHECK(integer(ctx,invoke(ctx,fn,a,key,41))==(store?41:31));
#ifdef CONFIG_ASM_AARCH64
    JSFunctionBytecode *code=JS_VALUE_GET_OBJ(fn)->u.func.function_bytecode;
    JSFeedbackVector *vector=js_ic_feedback(code);CHECK(vector&&vector->slot_count==1);
    CHECK(vector->slots[0].monomorphic.kind==(store?JS_IC_STORE_FIELD:JS_IC_LOAD_FIELD));
    uint64_t *misses=keyed?js_ic_test_keyed_misses:js_ic_test_named_misses;
    uint64_t before=misses[store];
#endif
    /* Establish a real record for the custom class before ablating lookup.
     * The rejected cross-class candidate skips this warmup in its archived
     * fixture; production deliberately retains its stronger class guards. */
    CHECK(integer(ctx,invoke(ctx,fn,b,key,42))==(store?42:33));
    CHECK(reads==0&&writes==0);
#ifdef CONFIG_ASM_AARCH64
    CHECK(misses[store]==before+1);
    CHECK(vector->slots[0].state==JS_IC_POLYMORPHIC&&vector->slots[0].count==2);
    before=misses[store];
    uint32_t *bucket=&pb->shape->hash_table[atom&pb->shape->prop_hash_mask],saved=*bucket;
    CHECK(saved);*bucket=0;
#endif
    JSValue result=invoke(ctx,fn,b,key,42);
#ifdef CONFIG_ASM_AARCH64
    *bucket=saved;
#endif
    CHECK(integer(ctx,result)==(store?42:33));CHECK(reads==0&&writes==0);
#ifdef CONFIG_ASM_AARCH64
    CHECK(misses[store]==before);CHECK(vector->slots[0].state==JS_IC_POLYMORPHIC);
#endif
    CHECK(integer(ctx,JS_GetProperty(ctx,b,atom))==(store?42:33));
    /* Same-name descriptor mutation must invalidate a warmed own-field entry. */
    if(store) {
        CHECK(JS_DefinePropertyValue(ctx,b,atom,JS_NewInt32(ctx,45),JS_PROP_CONFIGURABLE|JS_PROP_ENUMERABLE)==1);
        result=invoke(ctx,fn,b,key,46);CHECK(JS_IsException(result));
        JS_FreeValue(ctx,JS_GetException(ctx));CHECK(integer(ctx,JS_GetProperty(ctx,b,atom))==45);
    } else {
        JSValue getter=eval(ctx,"(function(){return 47;})");
        CHECK(JS_DefinePropertyGetSet(ctx,b,atom,getter,JS_UNDEFINED,JS_PROP_CONFIGURABLE)==1);
        CHECK(integer(ctx,invoke(ctx,fn,b,key,0))==47);
    }
    CHECK(reads==0&&writes==0);
    JS_FreeValue(ctx,fn);JS_FreeValue(ctx,a);JS_FreeValue(ctx,b);
    JS_FreeValue(ctx,key);JS_FreeAtom(ctx,atom);
}

static void special(JSContext *ctx,JSClassID custom,BOOL keyed)
{
    /* An equal empty shape does not make an exotic lookup a cached missing
     * property. This still requires the receiver class guard. */
    JSValue a=JS_NewObjectProto(ctx,JS_NULL),b=JS_NewObjectProtoClass(ctx,JS_NULL,custom);
    CHECK(JS_VALUE_GET_OBJ(a)->shape==JS_VALUE_GET_OBJ(b)->shape);
    JSValue key=JS_NewString(ctx,"absent"),fn=eval(ctx,keyed?
        "(function(o,k){return o[k];})":"(function(o){return o.absent;})");
    JSValue result=invoke(ctx,fn,a,key,0);CHECK(JS_IsUndefined(result));JS_FreeValue(ctx,result);
    unsigned before=reads;CHECK(integer(ctx,invoke(ctx,fn,b,key,0))==999);CHECK(reads==before+1);
    JS_FreeValue(ctx,fn);JS_FreeValue(ctx,key);JS_FreeValue(ctx,a);JS_FreeValue(ctx,b);
}

int main(void)
{
    JSRuntime *rt=JS_NewRuntime();CHECK(rt);JSContext *ctx=JS_NewContext(rt);CHECK(ctx);
    JSClassID custom=0;JSClassDef definition={.class_name="ICOwnExotic",.exotic=&exotic};
    JS_NewClassID(&custom);CHECK(JS_NewClass(rt,custom,&definition)==0);
    for(unsigned keyed=0;keyed<2;keyed++)for(unsigned store=0;store<2;store++)own(ctx,custom,keyed,store);
    for(unsigned keyed=0;keyed<2;keyed++)special(ctx,custom,keyed);
    JS_RunGC(rt);JS_FreeContext(ctx);JS_FreeRuntime(rt);
    printf("own class IC: %u checks\n",checks);return 0;
}
