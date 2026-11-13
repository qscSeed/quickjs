/* QuickJS shell adapter for unmodified JetStream 2.2. MIT license.
 * One selected workload per process; the upstream driver owns iterations,
 * validation, timing and scoring. No engine or workload patch is needed.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../quickjs.h"
#include "../quickjs-libc.h"

static unsigned source_loads;

static char *read_file(const char *path, size_t *size)
{
    FILE *f = fopen(path, "rb");
    char *data;
    long length;
    if (!f)
        return NULL;
    if (fseek(f, 0, SEEK_END) || (length = ftell(f)) < 0 || fseek(f, 0, SEEK_SET)) {
        fclose(f);
        return NULL;
    }
    data = malloc((size_t)length + 1);
    if (!data) { fclose(f); return NULL; }
    int failed = fread(data, 1, length, f) != (size_t)length;
    failed |= fclose(f) != 0;
    if (failed) { free(data); return NULL; }
    data[length] = 0;
    *size = length;
    return data;
}

static JSValue js_read_file(JSContext *ctx, JSValueConst self, int argc, JSValueConst *argv)
{
    (void)self; (void)argc;
    const char *path = JS_ToCString(ctx, argv[0]);
    if (!path) return JS_EXCEPTION;
    size_t size;
    char *data = read_file(path, &size);
    JSValue value = data ? JS_NewStringLen(ctx, data, size) : JS_ThrowTypeError(ctx, "cannot read %s", path);
    free(data);
    JS_FreeCString(ctx, path);
    return value;
}

static JSValue js_load_string(JSContext *ctx, JSValueConst self, int argc, JSValueConst *argv)
{
    (void)self; (void)argc;
    size_t size;
    const char *source = JS_ToCStringLen(ctx, &size, argv[0]);
    if (!source) return JS_EXCEPTION;
    JSValue value = JS_Eval(ctx, source, size, "<JetStream-realm>", JS_EVAL_TYPE_GLOBAL);
    JS_FreeCString(ctx, source);
    return value;
}

static JSValue js_load(JSContext *ctx, JSValueConst self, int argc, JSValueConst *argv)
{
    (void)self;
    JSValue value = JS_UNDEFINED;
    for (int i = 0; i < argc; i++) {
        const char *path = JS_ToCString(ctx, argv[i]);
        if (!path) { JS_FreeValue(ctx, value); return JS_EXCEPTION; }
        size_t size;
        char *source = read_file(path, &size);
        JS_FreeValue(ctx, value);
        if (source) {
            source_loads++;
            value = JS_Eval(ctx, source, size, path, JS_EVAL_TYPE_GLOBAL);
        } else {
            value = JS_ThrowTypeError(ctx, "cannot load %s", path);
        }
        free(source);
        JS_FreeCString(ctx, path);
        if (JS_IsException(value)) break;
    }
    return value;
}

static void install(JSContext *ctx);

static JSValue js_run_string(JSContext *ctx, JSValueConst self, int argc, JSValueConst *argv)
{
    (void)self;
    JSContext *realm = JS_NewContext(JS_GetRuntime(ctx));
    if (!realm) return JS_ThrowOutOfMemory(ctx);
    install(realm);
    JSValue result = argc ? js_load_string(realm, JS_UNDEFINED, argc, argv) : JS_UNDEFINED;
    JSValue global = JS_UNDEFINED;
    if (JS_IsException(result)) {
        JSValue error = JS_GetException(realm);
        global = JS_Throw(ctx, error);
    } else {
        global = JS_GetGlobalObject(realm);
    }
    JS_FreeValue(realm, result);
    /* Realm functions retain their creation context. Dropping this native
     * reference lets the ordinary runtime collect an unreachable realm. */
    JS_FreeContext(realm);
    return global;
}

static void install(JSContext *ctx)
{
    js_std_add_helpers(ctx, 0, NULL);
    JSValue global = JS_GetGlobalObject(ctx);
    JS_SetPropertyStr(ctx, global, "readFile", JS_NewCFunction(ctx, js_read_file, "readFile", 1));
    JS_SetPropertyStr(ctx, global, "read", JS_NewCFunction(ctx, js_read_file, "read", 1));
    JS_SetPropertyStr(ctx, global, "load", JS_NewCFunction(ctx, js_load, "load", 1));
    JS_SetPropertyStr(ctx, global, "loadString", JS_NewCFunction(ctx, js_load_string, "loadString", 1));
    JS_SetPropertyStr(ctx, global, "runString", JS_NewCFunction(ctx, js_run_string, "runString", 1));
    JS_FreeValue(ctx, global);
}

int main(int argc, char **argv)
{
    if (argc == 2 && !strcmp(argv[1], "--backend")) {
        puts(JS_GetInterpreterBackend()); return 0;
    }
    if (argc < 2 || argc > 3) {
        fprintf(stderr, "usage: jetstream-shell --list | WORKLOAD [ITERATIONS]\nRun from the upstream JetStream2.2 directory.\n");
        return 2;
    }
    int list = !strcmp(argv[1], "--list"), status = 0;
    JSRuntime *rt = JS_NewRuntime();
    if (!rt) return 2;
    JS_SetMaxStackSize(rt, 8 * 1024 * 1024);
    JSContext *ctx = JS_NewContext(rt);
    if (!ctx) { JS_FreeRuntime(rt); return 2; }
    install(ctx);
    setvbuf(stdout, NULL, _IOLBF, 0);
    JSValue global = JS_GetGlobalObject(ctx), tests = JS_NewArray(ctx);
    if (!list) JS_SetPropertyUint32(ctx, tests, 0, JS_NewString(ctx, argv[1]));
    JS_SetPropertyStr(ctx, global, "testList", tests);
    if (argc == 3) {
        int iterations = atoi(argv[2]);
        if (iterations < 5) { status = 2; goto done; }
        JS_SetPropertyStr(ctx, global, "testIterationCount", JS_NewInt32(ctx, iterations));
    }
    const char *source = list ?
        "const isInBrowser=false,isD8=false,isSpiderMonkey=false; console={log:print};"
        "load('./JetStreamDriver.js');"
        "print(JSON.stringify(testPlans.map(p=>({name:p.name,files:p.files,preload:p.preload,"
        "group:Symbol.keyFor(p.testGroup),iterations:getIterationCount(p),wasm:!!p.wasmPath}))));" :
        "const isInBrowser=false,isD8=false,isSpiderMonkey=false; console={log:print};"
        "load('./JetStreamDriver.js');"
        "globalThis.__completion=(async()=>{await JetStream.initialize();"
        "for(const b of JetStream.benchmarks){const process=b.processResults;"
        "b.processResults=function(results){this.__raw=Array.from(results);return process.call(this,results);};}"
        "await JetStream.start();"
        "print('QJS_JETSTREAM_RESULT '+JSON.stringify({results:JSON.parse(JetStream.resultsJSON()),"
        "raw:JetStream.benchmarks.map(b=>({name:b.name,iterations:b.iterations,results:b.__raw}))}));return true;})();";
    JSValue value = JS_Eval(ctx, source, strlen(source), "<JetStream-adapter>", JS_EVAL_TYPE_GLOBAL);
    if (JS_IsException(value)) { js_std_dump_error(ctx); status = 1; }
    JS_FreeValue(ctx, value);
    if (!status && !list) {
        JSContext *job_ctx;
        int pending;
        while ((pending = JS_ExecutePendingJob(rt, &job_ctx)) > 0) {}
        if (pending < 0) { js_std_dump_error(job_ctx); status = 1; }
        JSValue promise = JS_GetPropertyStr(ctx, global, "__completion");
        if (JS_PromiseState(ctx, promise) != JS_PROMISE_FULFILLED) {
            JSValue error = JS_PromiseResult(ctx, promise);
            const char *message = JS_ToCString(ctx, error);
            fprintf(stderr, "JetStream completion failed: %s\n", message ? message : "pending");
            JS_FreeCString(ctx, message); JS_FreeValue(ctx, error); status = 1;
        }
        JS_FreeValue(ctx, promise);
    }
done:
    fprintf(stderr, "backend=%s source_loads=%u\n", JS_GetInterpreterBackend(), source_loads);
    JS_FreeValue(ctx, global);
    JS_FreeContext(ctx);
    JS_FreeRuntime(rt);
    return status;
}
