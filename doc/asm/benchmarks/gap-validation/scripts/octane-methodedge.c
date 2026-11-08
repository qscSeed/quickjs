/* Fixed-work diagnostic using unmodified, serialized Octane functions.
 * Not an Octane score runner. Compilation/loading helpers are shared. */
#define main octane_full_main
#include "octane-bytecode.c"
#undef main
#include <errno.h>

static JSValue native_one(JSContext *ctx, JSValueConst self, int argc, JSValueConst *argv)
{ (void)ctx;(void)self;(void)argc;(void)argv;return JS_MKVAL(JS_TAG_INT,1); }
static double monotonic_seconds(void)
{
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec + ts.tv_nsec * 1e-9;
}
static int invoke(JSContext *ctx, JSValue fn)
{
    JSValue value = JS_Call(ctx, fn, JS_UNDEFINED, 0, NULL);
    int failed = JS_IsException(value);
    if (failed) js_std_dump_error(ctx);
    JS_FreeValue(ctx, value);
    return failed;
}
int main(int argc, char **argv)
{
    if (argc != 6 || (strcmp(argv[2], "richards") && strcmp(argv[2], "typescript"))) {
        fprintf(stderr, "usage: %s BYTECODE_DIR richards|typescript ITERATIONS WARMUP READY_FILE\n", argv[0]);
        return 2;
    }
    char *end;
    errno = 0;
    long count = strtol(argv[3], &end, 10);
    if (errno || *end || count < 1 || count > 10000000) return 2;
    long warmup = strtol(argv[4], &end, 10);
    if (errno || *end || warmup < 0 || warmup > 10000000) return 2;
    int ts = !strcmp(argv[2], "typescript"), failed = 0;
    JSRuntime *rt = JS_NewRuntime();
    if (!rt) return 2;
    JS_SetMaxStackSize(rt, 8 * 1024 * 1024);
    JSContext *ctx = JS_NewContext(rt);
    if (!ctx) { JS_FreeRuntime(rt); return 2; }
    bytecode_dir = argv[1];
    const char *names[] = {"base.js", ts ? "typescript.js" : "richards.js",
                         "typescript-input.js", "typescript-compiler.js"};
    for (int i = 0; i < (ts ? 4 : 2); i++) {
        JSValue value = load_bytecode(ctx, names[i]);
        failed = JS_IsException(value);
        if (failed) js_std_dump_error(ctx);
        JS_FreeValue(ctx, value);
        if (failed) goto done;
    }
    JSValue global = JS_GetGlobalObject(ctx);
    if (getenv("QJS_DIAG_NATIVE_CALLEE")) {
        JSValue holder=JS_GetPropertyStr(ctx,global,"holder");
        if (JS_SetPropertyStr(ctx,holder,"callee",JS_NewCFunction(ctx,native_one,"callee",0))<0) abort();
        JS_FreeValue(ctx,holder);
    }
    JSValue fn = JS_GetPropertyStr(ctx, global, ts ? "runTypescript" : "runRichards");
    for (long i = 0; i < warmup && !failed; i++) failed = invoke(ctx, fn);
    if (!failed) {
        FILE *ready = fopen(argv[5], "w");
        if (!ready) failed = 1;
        else { fputs("ready\n", ready); fclose(ready); }
    }
    double start = monotonic_seconds();
    for (long i = 0; i < count && !failed; i++) failed = invoke(ctx, fn);
    double elapsed = monotonic_seconds() - start;
    printf("backend=%s suite=%s iterations=%ld warmup=%ld seconds=%.9f ns_per_iteration=%.3f bytecode_files_loaded=%u source_files_loaded=0 success=%d\n",
           JS_GetInterpreterBackend(), argv[2], count, warmup, elapsed,
           elapsed * 1e9 / count, load_count, !failed);
    JS_FreeValue(ctx, fn);
    JS_FreeValue(ctx, global);
done:
    JS_FreeContext(ctx);
    JS_FreeRuntime(rt);
    return failed;
}
