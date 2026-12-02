#include "quickjs.h"
#include <libproc.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
static struct rusage_info_v4 snapshot(void)
{
    struct rusage_info_v4 r = {0};
    if (proc_pid_rusage(getpid(), RUSAGE_INFO_V4, (rusage_info_t *)&r) || !r.ri_instructions || !r.ri_cycles)
        abort();
    return r;
}
int main(int argc, char **argv)
{
    const char *source = "(function(){var a=[];for(var i=0;i<1024;i++)a.push(i+0.5);return {"
        "read:function(n){var s=0;for(var i=0;i<n;i++)s+=a[i&1023];return s;},"
        "write:function(n){for(var i=0;i<n;i++)a[i&1023]=i+0.5;return a[(n-1)&1023];}};})()";
    if (argc != 2 || (strcmp(argv[1],"read") && strcmp(argv[1],"write"))) return 2;
    const int n = 4000000;
    JSRuntime *rt = JS_NewRuntime();
    JSContext *ctx = JS_NewContext(rt);
    JSValue object = JS_Eval(ctx, source, strlen(source), "<dense-work>", JS_EVAL_TYPE_GLOBAL);
    if (JS_IsException(object)) abort();
    JSValue function = JS_GetPropertyStr(ctx, object, argv[1]);
    JSValue count = JS_NewInt32(ctx, 10000);
    JSValue result = JS_Call(ctx, function, JS_UNDEFINED, 1, &count);
    if (JS_IsException(result)) abort();
    JS_FreeValue(ctx,result);
    count = JS_NewInt32(ctx,n);
    struct rusage_info_v4 start = snapshot();
    result = JS_Call(ctx,function,JS_UNDEFINED,1,&count);
    struct rusage_info_v4 end = snapshot();
    double actual;
    double expected = !strcmp(argv[1],"read") ? (double)(n/1024)*524288.0+(double)(n%1024)*(n%1024)*0.5 : n-0.5;
    if (JS_IsException(result) || JS_ToFloat64(ctx,&actual,result) || actual != expected) abort();
    printf("{\"operation\":\"%s\",\"iterations\":%d,\"result\":%.1f,\"instructions\":%llu,\"cycles\":%llu}\n",argv[1],n,actual,
           (unsigned long long)(end.ri_instructions-start.ri_instructions),(unsigned long long)(end.ri_cycles-start.ri_cycles));
    JS_FreeValue(ctx,result);JS_FreeValue(ctx,function);JS_FreeValue(ctx,object);JS_FreeContext(ctx);JS_FreeRuntime(rt);
    return 0;
}
