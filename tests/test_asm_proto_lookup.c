/* Test the original C fallback count as well as lookup/receiver semantics. */
#define CONFIG_ASM_PROTO_LOOKUP_TEST 1
#ifndef EXPECT_FAST_PROTOTYPE_LOOKUP
#define EXPECT_FAST_PROTOTYPE_LOOKUP 1
#endif
#include "../quickjs.c"
#if !defined(CONFIG_ASM_AARCH64)
int main(void) { puts("native AArch64-only check skipped"); return 0; }
#else
static unsigned checks,polls;
#define CHECK(c) do{checks++;if(!(c)){fprintf(stderr,"prototype check %d: %s\n",__LINE__,#c);abort();}}while(0)
static JSValue eval(JSContext *ctx,const char *source){JSValue v=JS_Eval(ctx,source,strlen(source),"<proto-lookup>",JS_EVAL_TYPE_GLOBAL);if(JS_IsException(v)){JSValue e=JS_GetException(ctx);const char *m=JS_ToCString(ctx,e);fprintf(stderr,"%s\n",m?m:"exception");abort();}return v;}
static uint64_t count(void){return js_asm_test_field_get_calls[0]+js_asm_test_field_get_calls[1]+js_asm_test_field_get_calls[2];}
static void reset(void){memset(js_asm_test_field_get_calls,0,sizeof(js_asm_test_field_get_calls));}
static void check_int(JSContext *ctx,JSValue v,int wanted){int n;CHECK(!JS_IsException(v));CHECK(JS_ToInt32(ctx,&n,v)==0&&n==wanted);JS_FreeValue(ctx,v);CHECK(ctx->rt->current_stack_frame==NULL);}
static void integer_case(JSContext *ctx,const char *fn,JSValue receiver,int expected,int off_calls,int on_calls){JSValue f=eval(ctx,fn);reset();ctx->interrupt_counter=1000;JSValue v=JS_Call(ctx,f,JS_UNDEFINED,1,&receiver);if(count()!=(EXPECT_FAST_PROTOTYPE_LOOKUP?on_calls:off_calls))fprintf(stderr,"case %s count=%llu expected=%d\n",fn,(unsigned long long)count(),EXPECT_FAST_PROTOTYPE_LOOKUP?on_calls:off_calls);CHECK(count()==(EXPECT_FAST_PROTOTYPE_LOOKUP?on_calls:off_calls));check_int(ctx,v,expected);JS_FreeValue(ctx,f);}
static int abort_poll(JSRuntime *rt,void *opaque){(void)rt;(void)opaque;polls++;return 1;}
int main(void){JSRuntime *rt=JS_NewRuntime();CHECK(rt);JS_SetMaxStackSize(rt,8*1024*1024);JSContext *ctx=JS_NewContext(rt);CHECK(ctx);
 JSValue str=JS_NewString(ctx,"abc");JSProperty *pr;JSAtom atom=JS_NewAtom(ctx,"charCodeAt");JSShapeProperty *desc=find_own_property(&pr,JS_VALUE_GET_OBJ(ctx->class_proto[JS_CLASS_STRING]),atom);CHECK(desc);int cold=(desc->flags&JS_PROP_TMASK)!=JS_PROP_NORMAL;JS_FreeAtom(ctx,atom);
 integer_case(ctx,"(function(s){return s.charCodeAt(1)})",str,98,1,cold);integer_case(ctx,"(function(s){return s.charCodeAt(1)})",str,98,1,0);integer_case(ctx,"(function(s){return s.length})",str,3,0,0);integer_case(ctx,"(function(s){return s[0].length})",str,1,0,0);
 JSValue method=JS_GetPropertyStr(ctx,ctx->class_proto[JS_CLASS_ARRAY],"push");CHECK(!JS_IsException(method));JS_FreeValue(ctx,method);
 JSValue a=JS_NewArray(ctx);integer_case(ctx,"(function(a){return a.push(12)})",a,1,1,0);integer_case(ctx,"(function(a){return a.length})",a,1,0,0);
 JSValue setup=eval(ctx,"String.prototype.__proto_test_value=47;Array.prototype.__proto_test_value=61;true");JS_FreeValue(ctx,setup);
 integer_case(ctx,"(function(s){return s.__proto_test_value})",str,47,1,0);integer_case(ctx,"(function(a){return a.__proto_test_value})",a,61,1,0);
 /* Getter fallback must retain the original primitive/object receiver. */
 setup=eval(ctx,"Object.defineProperty(String.prototype,'__proto_test_get',{configurable:true,get:function(){'use strict';return typeof this==='string'?73:-1}});Object.defineProperty(Array.prototype,'__proto_test_get',{configurable:true,get:function(){'use strict';return this.length+78}});true");JS_FreeValue(ctx,setup);
 integer_case(ctx,"(function(s){return s.__proto_test_get})",str,73,1,1);integer_case(ctx,"(function(a){return a.__proto_test_get})",a,79,1,1);
 JSValue f=eval(ctx,"(function(s){try{return s.__proto_test_get}catch(e){return 123}})");ctx->interrupt_counter=2;polls=0;JS_SetInterruptHandler(rt,abort_poll,NULL);JSValue v=JS_Call(ctx,f,JS_UNDEFINED,1,&str);CHECK(JS_IsException(v)&&polls==1&&rt->current_exception_is_uncatchable);JSValue e=JS_GetException(ctx);JS_FreeValue(ctx,e);JS_FreeValue(ctx,v);JS_FreeValue(ctx,f);JS_SetInterruptHandler(rt,NULL,NULL);ctx->interrupt_counter=1000;
 setup=eval(ctx,"delete String.prototype.__proto_test_get;delete Array.prototype.__proto_test_get;delete String.prototype.__proto_test_value;delete Array.prototype.__proto_test_value;true");JS_FreeValue(ctx,setup);
 v=eval(ctx,"(()=>{function a(c){if(!c)throw Error('assert')};let calls=0;const p=new Proxy({}, {get(t,k,r){calls++;a(Array.isArray(r));return 88}});const x=[];Object.setPrototypeOf(x,p);a(x.foo===88&&calls===1);const y=[];Object.defineProperty(y,'foo',{get(){delete this.foo;return 42},configurable:true});a(y.foo===42);a(y.foo===undefined);const slow=[];Object.defineProperty(slow,'0',{get(){return 17},configurable:true});a(slow[0]===17);a(slow.push(2)===2);a(slow[1]===2);const saved=Object.getPrototypeOf(String.prototype);try{Object.setPrototypeOf(String.prototype,new Proxy({}, {get(t,k,r){a(r==='abc');return 93}}));a('abc'.not_present===93)}finally{Object.setPrototypeOf(String.prototype,saved)};const o={};Object.defineProperty(o,'x',{get(){throw Error('marker')}});let caught=false;try{o.x}catch(e){caught=e.message==='marker'}a(caught);a(('a'+'bc').charCodeAt(2)===99);a('𝄞'.charCodeAt(1)===0xdd1e);return true})()");CHECK(JS_ToBool(ctx,v)==1);JS_FreeValue(ctx,v);
 /* Use the context's actual primitive prototype, including raw contexts and
  * foreign strings. No native frame or additional poll is introduced. */
 JSValue saved=JS_DupValue(ctx,ctx->class_proto[JS_CLASS_STRING]);JSValue replacement=JS_NewObject(ctx);JS_SetPropertyStr(ctx,replacement,"foo",JS_NewInt32(ctx,10));JS_SetClassProto(ctx,JS_CLASS_STRING,replacement);
 integer_case(ctx,"(function(s){return s.foo})",str,10,1,0);JS_SetClassProto(ctx,JS_CLASS_STRING,JS_NULL);integer_case(ctx,"(function(s){return s.length})",str,3,0,0);v=eval(ctx,"'abc'.foo===undefined");CHECK(JS_ToBool(ctx,v)==1);JS_FreeValue(ctx,v);
 JSValue proto=JS_NewObject(ctx);JS_SetPropertyStr(ctx,proto,"foo",JS_NewInt32(ctx,10));JS_SetClassProto(ctx,JS_CLASS_STRING,proto);
 JSContext *other=JS_NewContext(rt);CHECK(other);proto=JS_NewObject(other);JS_SetPropertyStr(other,proto,"foo",JS_NewInt32(other,42));JS_SetClassProto(other,JS_CLASS_STRING,proto);JSValue foreign=eval(other,"(function(s){return s.foo})"),parent=eval(ctx,"(function(g,s){return g(s)+s.foo})");JSValue args[]={foreign,str};ctx->interrupt_counter=1000;other->interrupt_counter=1000;reset();v=JS_Call(ctx,parent,JS_UNDEFINED,2,args);CHECK(count()==(EXPECT_FAST_PROTOTYPE_LOOKUP?0:2));CHECK(ctx->interrupt_counter==998&&other->interrupt_counter==1000);check_int(ctx,v,52);JS_FreeValue(ctx,parent);JS_FreeValue(other,foreign);JS_FreeContext(other);JS_SetClassProto(ctx,JS_CLASS_STRING,saved);
 JS_FreeValue(ctx,a);JS_FreeValue(ctx,str);JS_FreeContext(ctx);JS_FreeRuntime(rt);printf("prototype lookup: %u checks passed (active=%d)\n",checks,EXPECT_FAST_PROTOTYPE_LOOKUP);return 0;}

#endif
