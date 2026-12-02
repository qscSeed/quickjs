/* Exercise the actual generated PC decoder, including unsigned high bits.
 * Mutated operands are restored before freeing or serializing bytecode. */
#define CONFIG_IC_TEST 1
#include "../quickjs.c"
#include "ic-site-test.h"
static unsigned __maybe_unused checks;
#define CHECK(c) do { checks++; if (!(c)) { \
    fprintf(stderr,"IC decode check %d: %s\n",__LINE__,#c);abort(); \
} } while (0)

#ifndef CONFIG_ASM_AARCH64
int main(void) { puts("IC decode: native decoder checks require AArch64");return 0; }
#else
static JSValue eval(JSContext *ctx,const char *source)
{
    JSValue v=JS_Eval(ctx,source,strlen(source),"<ic-decode>",JS_EVAL_TYPE_GLOBAL);
    CHECK(!JS_IsException(v));return v;
}
static JSFunctionBytecode *bytecode(JSValue fn)
{ CHECK(JS_VALUE_GET_OBJ(fn)->class_id==JS_CLASS_BYTECODE_FUNCTION);return JS_VALUE_GET_OBJ(fn)->u.func.function_bytecode; }
static int call(JSContext *ctx,JSValue fn,JSValue root,BOOL store)
{
    JSValue args[]={root,JS_NewInt32(ctx,17)};
    JSValue v=JS_Call(ctx,fn,JS_UNDEFINED,store?2:1,args);int n=0;
    CHECK(!JS_IsException(v));CHECK(JS_ToInt32(ctx,&n,v)==0);JS_FreeValue(ctx,v);
    CHECK(ctx->rt->current_stack_frame==NULL);return n;
}

static void bounded_index(JSContext *ctx)
{
    const char *sources[]={
        "(function(o){return o.value+1;})",
        "(function(o){return o.length+1;})",
        "(function(o,v){o.value=v;return v+1;})",
        "(function(o){return o.method()+1;})",
    };
    const uint32_t indices[]={1,UINT32_C(0x7fffffff),UINT32_C(0x80000000),UINT32_MAX-1,UINT32_MAX};
    for(unsigned kind=0;kind<countof(sources);kind++) {
        BOOL store=kind==2;
        JSValue root=eval(ctx,"({value:17,length:17,method:function(){return this.value;}})");
        JSValue fn=eval(ctx,sources[kind]);CHECK(call(ctx,fn,root,store)==18);
        JSFunctionBytecode *b=bytecode(fn);JSFeedbackVector *fb=js_ic_feedback(b);
        CHECK(fb&&fb->slot_count==1);JSICFeedbackSlot *site=fb->slots;
        uint32_t pc=ic_site_pc(b,0);CHECK(pc!=UINT32_MAX);
        uint8_t *operand=b->byte_code_buf+pc+short_opcode_info(b->byte_code_buf[pc]).size-4;
        uint32_t original=get_u32(operand);CHECK(original==0);
        uint64_t before=js_ic_test_named_misses[store];
        for(unsigned i=0;i<countof(indices);i++) {
            put_u32(operand,indices[i]);
            int n=call(ctx,fn,root,store);put_u32(operand,original);
            CHECK(n==18);CHECK(js_ic_test_named_misses[store]==before);
            CHECK(js_ic_feedback(b)==fb&&site->state==JS_IC_MONOMORPHIC);
        }
        CHECK(call(ctx,fn,root,store)==18);CHECK(js_ic_test_named_misses[store]==before);
        JS_FreeValue(ctx,fn);JS_FreeValue(ctx,root);
    }
}

static void unsigned_atom(JSContext *ctx)
{
    const uint32_t keys[]={0,1,UINT32_C(0x7ffffffe),UINT32_C(0x7fffffff)};
    for(unsigned store=0;store<2;store++) {
        JSValue root=eval(ctx,"({value:17})");
        for(unsigned i=0;i<countof(keys);i++)
            CHECK(JS_SetPropertyUint32(ctx,root,keys[i],JS_NewInt32(ctx,29+i))==1);
        JSValue fn=eval(ctx,store?"(function(o,v){o.value=v;return v+1;})":"(function(o){return o.value+1;})");
        CHECK(call(ctx,fn,root,store)==18);JSFunctionBytecode *b=bytecode(fn);
        JSFeedbackVector *fb=js_ic_feedback(b);CHECK(fb&&fb->slot_count==1);
        uint32_t pc=ic_site_pc(b,0);CHECK(pc!=UINT32_MAX);uint8_t *operand=b->byte_code_buf+pc+1;
        JSAtom original=get_u32(operand);
        /* Disable feedback while changing the named key: a named cache is
         * intentionally keyed by its immutable bytecode access site. */
        js_ic_feedback_set(b,&js_ic_disabled_feedback);
        uint64_t before=js_ic_test_named_misses[store];
        for(unsigned i=0;i<countof(keys);i++) {
            JSAtom atom=__JS_AtomFromUInt32(keys[i]);
            CHECK(atom&UINT32_C(0x80000000));put_u32(operand,atom);
            int n=call(ctx,fn,root,store);put_u32(operand,original);
            CHECK(n==(store?18:30+(int)i));
            if(store) {
                JSValue v=JS_GetPropertyUint32(ctx,root,keys[i]);
                CHECK(JS_IsNumber(v)&&JS_VALUE_GET_INT(v)==17);JS_FreeValue(ctx,v);
            }
        }
        CHECK(js_ic_test_named_misses[store]==before);
        CHECK(js_ic_feedback(b)==&js_ic_disabled_feedback);
        js_ic_feedback_set(b,fb);
        CHECK(call(ctx,fn,root,store)==18);
        JS_FreeValue(ctx,fn);JS_FreeValue(ctx,root);
    }
}

int main(void)
{
    JSRuntime *rt=JS_NewRuntime();CHECK(rt);JSContext *ctx=JS_NewContext(rt);CHECK(ctx);
    bounded_index(ctx);unsigned_atom(ctx);
    JS_FreeContext(ctx);JS_FreeRuntime(rt);
    printf("IC decode: %u checks passed\n",checks);return 0;
}
#endif
