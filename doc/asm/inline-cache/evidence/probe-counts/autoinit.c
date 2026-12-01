#define CONFIG_IC_TEST 1
#include "../quickjs.c"
static unsigned checks;
#define CHECK(c) do {checks++;if(!(c)){fprintf(stderr,"check %d: %s\n",__LINE__,#c);abort();}}while(0)
#include "../tests/ic-test-common.h"
int main(void){
 JSRuntime *rt=JS_NewRuntime();JSContext *ctx=JS_NewContext(rt);CHECK(ctx);
 JSValue root=eval(ctx,"/x/"),fn=eval(ctx,"(function(r){return r.exec('x');})");
 JSAtom key=JS_NewAtom(ctx,"exec");JSObject *proto=JS_VALUE_GET_OBJ(ctx->class_proto[JS_CLASS_REGEXP]);JSProperty *value;
 JSShapeProperty *property=find_own_property(&value,proto,key);CHECK(property);printf("before flags=%x kind=%x\n",property->flags,property->flags&JS_PROP_TMASK);
 CHECK((property->flags&JS_PROP_TMASK)==JS_PROP_AUTOINIT);
 JSValue result=call(ctx,fn,root);CHECK(JS_IsArray(ctx,result));JS_FreeValue(ctx,result);
 property=find_own_property(&value,proto,key);CHECK(property);CHECK(!(property->flags&JS_PROP_TMASK));
 JSFeedbackVector *vector=js_ic_feedback(bytecode(fn));CHECK(vector&&vector->slot_count==1);
 JSICHandler *h=&vector->slots[0].monomorphic;printf("after kind=%u validity=%p misses=%llu flags=%x\n",h->kind,(void*)h->validity,(unsigned long long)js_ic_test_named_misses[0],property->flags);CHECK(h->kind==JS_IC_FALLBACK);
 uint64_t before=js_ic_test_named_misses[0];for(int i=0;i<1000;i++){result=call(ctx,fn,root);CHECK(JS_IsArray(ctx,result));JS_FreeValue(ctx,result);}
 CHECK(h->kind==JS_IC_FALLBACK);CHECK(js_ic_test_named_misses[0]==before);
 js_ic_named_record(rt,bytecode(fn),vector->slots[0].pc_offset,root,key,FALSE);
 CHECK(h->kind==JS_IC_LOAD_PROTO_FIELD&&h->validity&&h->validity->valid);
 uint32_t *bucket=&proto->shape->hash_table[key&proto->shape->prop_hash_mask],saved=*bucket;CHECK(saved);before=js_ic_test_named_misses[0];*bucket=0;
 result=JS_Call(ctx,fn,JS_UNDEFINED,1,&root);*bucket=saved;CHECK(!JS_IsException(result));CHECK(JS_IsArray(ctx,result));JS_FreeValue(ctx,result);CHECK(js_ic_test_named_misses[0]==before);
 printf("manual refresh kind=%u; actual hash-ablated method hit; %u checks\n",h->kind,checks);
 JS_FreeValue(ctx,fn);JS_FreeValue(ctx,root);JS_FreeAtom(ctx,key);JS_FreeContext(ctx);JS_FreeRuntime(rt);return 0;
}
