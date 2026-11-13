/* Differential test against the original setter, including raw float bits. */
#define CONFIG_ASM_TYPED_STORE_TEST 1
#ifndef EXPECT_FAST_TYPED_STORE
#define EXPECT_FAST_TYPED_STORE 1
#endif
#include "../quickjs.c"
#if !defined(CONFIG_ASM_AARCH64)
int main(void) { puts("native AArch64-only check skipped"); return 0; }
#else
static unsigned checks;
#define CHECK(c) do { checks++; if(!(c)){fprintf(stderr,"typed-store check %d: %s\n",__LINE__,#c);abort();}}while(0)
static JSValue eval(JSContext *ctx,const char *text) {
 JSValue v=JS_Eval(ctx,text,strlen(text),"<typed-store>",JS_EVAL_TYPE_GLOBAL);
 if(JS_IsException(v)){JSValue e=JS_GetException(ctx);const char *m=JS_ToCString(ctx,e);fprintf(stderr,"%s\n",m?m:"exception");abort();}return v;
}
static JSValue detach(JSContext *ctx,JSValueConst receiver,int argc,JSValueConst *argv) {
 (void)receiver;(void)argc;JS_DetachArrayBuffer(ctx,argv[0]);return JS_UNDEFINED;
}
static void matrix(JSContext *ctx) {
 const char *types[]={"Uint8ClampedArray","Int8Array","Uint8Array","Int16Array","Uint16Array","Int32Array","Uint32Array","Float16Array","Float32Array","Float64Array","BigInt64Array","BigUint64Array"};
 int indices[]={INT32_MIN,-1,0,1,7,8,9,INT32_MAX};
 int ints[]={INT32_MIN,-65537,-32769,-257,-256,-1,0,1,127,128,255,256,32767,32768,65535,65536,INT32_MAX};
 double floats[]={-0.0,0.5,-0.5,1.5,255.5,256.5,2147483648.0,-2147483649.0,4294967295.0,4294967296.0,1e100,-1e100,INFINITY,-INFINITY,NAN};
 uint64_t raw_nan[]={UINT64_C(0x7ff0000000000001),UINT64_C(0x7ff8123456789abc),UINT64_C(0xfff0000000000001),UINT64_C(0xfff8aabbccddeeff)};
 JSValue values[countof(ints)+countof(floats)+countof(raw_nan)];
 for(unsigned i=0;i<countof(ints);i++)values[i]=JS_NewInt32(ctx,ints[i]);
 for(unsigned i=0;i<countof(floats);i++)values[countof(ints)+i]=__JS_NewFloat64(ctx,floats[i]);
 for(unsigned i=0;i<countof(raw_nan);i++)values[countof(ints)+countof(floats)+i]=(JSValue){.u.uint64=raw_nan[i],.tag=JS_TAG_FLOAT64};
 JSValue fn=eval(ctx,"(function(a,i,v){'use strict';a[i]=v;})");
 for(unsigned type=0;type<countof(types);type++) for(int offset=0;offset<2;offset++) {
  char text[192];if(offset)snprintf(text,sizeof(text),"new %s(new ArrayBuffer(8*%s.BYTES_PER_ELEMENT+32),2*%s.BYTES_PER_ELEMENT,8)",types[type],types[type],types[type]);else snprintf(text,sizeof(text),"new %s(8)",types[type]);JSValue actual=eval(ctx,text),oracle=eval(ctx,text);
  size_t ao,al,ae,bo,bl,be,abytes,bbytes;
  JSValue ab=JS_GetTypedArrayBuffer(ctx,actual,&ao,&al,&ae),bb=JS_GetTypedArrayBuffer(ctx,oracle,&bo,&bl,&be);CHECK(!JS_IsException(ab)&&!JS_IsException(bb));
  uint8_t *a=JS_GetArrayBuffer(ctx,&abytes,ab),*b=JS_GetArrayBuffer(ctx,&bbytes,bb);CHECK(a&&b&&al==bl&&ao+al<=abytes&&bo+bl<=bbytes);
  for(unsigned i=0;i<countof(indices);i++) for(unsigned v=0;v<countof(values);v++) {
   memset(a,0x5a,abytes);memset(b,0x5a,bbytes);memset(a+ao,0xa5,al);memset(b+bo,0xa5,bl);JSValue key=JS_NewInt32(ctx,indices[i]);
   int status=JS_SetPropertyValue(ctx,oracle,key,values[v],JS_PROP_THROW_STRICT);
   if(status<0){JSValue e=JS_GetException(ctx);JS_FreeValue(ctx,e);}
   JSValue args[]={actual,key,values[v]};js_asm_test_set_key_calls=0;ctx->interrupt_counter=1000;
   JSValue result=JS_Call(ctx,fn,JS_UNDEFINED,3,args);CHECK(JS_IsException(result)==(status<0));
   if(JS_IsException(result)){JSValue e=JS_GetException(ctx);JS_FreeValue(ctx,e);}else CHECK(JS_IsUndefined(result));
   int supported=(type<7&&JS_VALUE_GET_TAG(values[v])==JS_TAG_INT)||((type==8||type==9)&&(JS_VALUE_GET_TAG(values[v])==JS_TAG_INT||JS_VALUE_GET_TAG(values[v])==JS_TAG_FLOAT64));
   int fast=EXPECT_FAST_TYPED_STORE&&supported&&(unsigned)indices[i]<8;
   CHECK(js_asm_test_set_key_calls==(fast?0:1));CHECK(ctx->interrupt_counter==999);CHECK(ctx->rt->current_stack_frame==NULL);
   if(abytes!=bbytes||memcmp(a,b,abytes)){fprintf(stderr,"raw data mismatch type=%s index=%d value=%u\n",types[type],indices[i],v);abort();}checks++;
   JS_FreeValue(ctx,result);
  }
  JS_FreeValue(ctx,ab);JS_FreeValue(ctx,bb);JS_FreeValue(ctx,actual);JS_FreeValue(ctx,oracle);
 }
 JS_FreeValue(ctx,fn);
}
int main(void) {
 JSRuntime *rt=JS_NewRuntime();CHECK(rt);JS_SetMaxStackSize(rt,8*1024*1024);JSContext *ctx=JS_NewContext(rt);CHECK(ctx);matrix(ctx);
 JSValue global=JS_GetGlobalObject(ctx);JS_SetPropertyStr(ctx,global,"detach",JS_NewCFunction(ctx,detach,"detach",1));JS_FreeValue(ctx,global);
 JSValue v=eval(ctx,
 "(()=>{function a(c){if(!c)throw Error('assert')}function put(o,k,v){'use strict';o[k]=v}"
 "for(const C of [Uint8Array,Uint32Array,Float32Array,Float64Array]){"
 "let x=new C(4),n=0;put(x,1,{valueOf(){n++;return 7}});a(x[1]===7&&n===1);"
 "put(x,'2',9);a(x[2]===9);put(x,true,11);a(x.true===11);"
 "put(x,-0,4);a(x[0]===4);put(x,1.5,42);a(x['1.5']===undefined);"
 "for(const key of [1,99,-1]){let threw=false;try{put(x,key,Symbol())}catch(e){threw=e instanceof TypeError}a(threw)}"
 "const buffer=x.buffer;n=0;put(x,1,{valueOf(){n++;detach(buffer);return 7}});a(n===1&&x.length===0);"
 "put(x,1,7);n=0;put(x,1,{valueOf(){n++;return 8}});a(n===1);"
 "}let s='';const x=new Uint8Array(4),k={toString(){s+='k';return '1'}},y={valueOf(){s+='v';return 5}};put(x,k,y);a(s==='kv'&&x[1]===5);"
 "const z=new Uint32Array(4);put(z,1,4294967295);a(z[1]===4294967295);"
 "const b=new BigInt64Array(4);put(b,1,-1n);a(b[1]===-1n);"
 "a((new Uint8Array(1)[0]=513)===513);a((new Uint8ClampedArray(1)[0]=513)===513);"
 "const returned=(o,k,v)=>(o[k]=v);a(Object.is(returned(new Float64Array(1),0,-0),-0));a(returned(new Float32Array(1),0,1e100)===1e100);"
 "let calls=0;const p=new Proxy({}, {set(t,k,v){calls++;return true}});put(p,1,2);a(calls===1);return true})()");CHECK(JS_ToBool(ctx,v)==1);JS_FreeValue(ctx,v);
 JSContext *other=JS_NewContext(rt);CHECK(other);
 JSValue foreign=eval(other,"new Float64Array(4)"),setter=eval(ctx,"(function(a,i,v){a[i]=v})");
 JSValue args[]={foreign,JS_NewInt32(ctx,1),__JS_NewFloat64(ctx,3.5)};
 ctx->interrupt_counter=1000;other->interrupt_counter=1000;js_asm_test_set_key_calls=0;
 v=JS_Call(ctx,setter,JS_UNDEFINED,3,args);CHECK(!JS_IsException(v));CHECK(ctx->interrupt_counter==999&&other->interrupt_counter==1000);CHECK(js_asm_test_set_key_calls==(EXPECT_FAST_TYPED_STORE?0:1));JS_FreeValue(ctx,v);
 v=JS_GetPropertyUint32(ctx,foreign,1);CHECK(JS_VALUE_GET_TAG(v)==JS_TAG_FLOAT64&&JS_VALUE_GET_FLOAT64(v)==3.5);JS_FreeValue(ctx,v);JS_FreeValue(ctx,setter);JS_FreeValue(other,foreign);JS_FreeContext(other);
 JS_FreeContext(ctx);JS_FreeRuntime(rt);printf("typed store: %u checks passed (active=%d)\n",checks,EXPECT_FAST_TYPED_STORE);return 0;
}

#endif
