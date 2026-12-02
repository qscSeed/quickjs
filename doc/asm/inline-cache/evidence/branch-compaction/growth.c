/* Fixed cold compilation work, with a preflight execution and wire checksum.
 * Deliberately separate from the original scored Octane suite. */
#include "quickjs.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
#include <assert.h>
static uint64_t now(void) {
    struct timespec t;assert(!clock_gettime(CLOCK_MONOTONIC,&t));
    return (uint64_t)t.tv_sec*1000000000+t.tv_nsec;
}
static JSValue compile(JSContext *ctx,const char *source,size_t len) {
    JSValue f=JS_Eval(ctx,source,len,"branch-growth.js",JS_EVAL_TYPE_GLOBAL|JS_EVAL_FLAG_COMPILE_ONLY);
    if(JS_IsException(f)) {
        JSValue e=JS_GetException(ctx);const char *s=JS_ToCString(ctx,e);
        fprintf(stderr,"compile failed: %s\n",s?s:"");abort();
    }
    return f;
}
int main(int argc,char **argv) {
    assert(argc==4);int branches=atoi(argv[1]),iterations=atoi(argv[2]);
    assert(branches>0&&branches<=8192&&iterations>0);
    size_t cap=(size_t)branches*48+128,len=0;
    char *source=malloc(cap);assert(source);
    len+=snprintf(source+len,cap-len,"(function(o){let n=0;\n");
    for(int i=0;i<branches;i++)len+=snprintf(source+len,cap-len,"if(o.x)n+=%d;\n",i);
    len+=snprintf(source+len,cap-len,"return n;})");assert(len<cap);
    JSRuntime *rt=JS_NewRuntime();assert(rt);JS_SetMaxStackSize(rt,8*1024*1024);
    JSContext *ctx=JS_NewContext(rt);assert(ctx);
    JSValue f=compile(ctx,source,len);size_t wire_len;
    uint8_t *wire=JS_WriteObject(ctx,&wire_len,f,JS_WRITE_OBJ_BYTECODE);assert(wire);
    uint64_t checksum=UINT64_C(14695981039346656037);
    for(size_t i=0;i<wire_len;i++)checksum=(checksum^wire[i])*UINT64_C(1099511628211);
    FILE *saved=fopen(argv[3],"wb");assert(saved);
    assert(fwrite(wire,1,wire_len,saved)==wire_len);assert(!fclose(saved));
    js_free(ctx,wire);
    JSValue fn=JS_EvalFunction(ctx,f);assert(!JS_IsException(fn));
    JSValue object=JS_NewObject(ctx);assert(!JS_IsException(object));
    for(int flag=0;flag<2;flag++) {
        assert(JS_SetPropertyStr(ctx,object,"x",JS_NewBool(ctx,flag))>=0);
        JSValue answer=JS_Call(ctx,fn,JS_UNDEFINED,1,&object);int value;
        assert(!JS_IsException(answer)&&!JS_ToInt32(ctx,&value,answer));
        assert(value==(flag?branches*(branches-1)/2:0));JS_FreeValue(ctx,answer);
    }
    JS_FreeValue(ctx,object);JS_FreeValue(ctx,fn);
    uint64_t start=now();
    for(int i=0;i<iterations;i++)JS_FreeValue(ctx,compile(ctx,source,len));
    uint64_t elapsed=now()-start;
    JS_FreeContext(ctx);JS_FreeRuntime(rt);free(source);
    printf("{\"branches\":%d,\"iterations\":%d,\"nanoseconds\":%llu,\"wire_bytes\":%zu,\"wire_fnv1a64\":\"%016llx\"}\n",branches,iterations,(unsigned long long)elapsed,wire_len,(unsigned long long)checksum);
    return 0;
}
