/* Offline Octane compiler and bytecode-only runner. MIT license.
 * Runtime load() accepts only the listed .qbc files; it never reads JS source.
 * eval/new Function inside the unmodified workloads remain enabled.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#include "quickjs.h"
#include "quickjs-libc.h"

extern void qjs_ic_work_checkpoint(void);
extern void __llvm_profile_reset_counters(void);
extern void qjs_ic_work_dump(void);
static const char *const files[] = {
    "base.js", "richards.js", "deltablue.js", "crypto.js", "raytrace.js",
    "earley-boyer.js", "regexp.js", "splay.js", "navier-stokes.js", "pdfjs.js",
    "mandreel.js", "gbemu-part1.js", "gbemu-part2.js", "code-load.js",
    "box2d.js", "zlib.js", "zlib-data.js", "typescript.js", "typescript-input.js",
    "typescript-compiler.js", "run.js"
};
static const char *bytecode_dir;
static const char *selected_suite;
static unsigned load_count;

/* Select benchmark registration entries, without changing or recompiling any
 * workload bytecode. All listed files still load; only timed suites change. */
static JSValue js_run_selected_suite(JSContext *ctx, JSValueConst this_val,
                                    int argc, JSValueConst *argv, int magic,
                                    JSValue *data)
{
    qjs_ic_work_checkpoint();__llvm_profile_reset_counters();
    JSValue config=JS_GetPropertyStr(ctx,this_val,"config");
    JS_SetPropertyStr(ctx,config,"doWarmup",JS_FALSE);
    JS_SetPropertyStr(ctx,config,"doDeterministic",JS_TRUE);
    JS_FreeValue(ctx,config);
    JSValue suites = JS_GetPropertyStr(ctx, this_val, "suites");
    JSValue filtered = JS_UNDEFINED, length;
    uint32_t count, matches = 0;
    (void)magic;
    if (JS_IsException(suites))
        goto fail;
    filtered = JS_NewArray(ctx);
    if (JS_IsException(filtered))
        goto fail;
    length = JS_GetPropertyStr(ctx, suites, "length");
    if (JS_IsException(length))
        goto fail;
    int status = JS_ToUint32(ctx, &count, length);
    JS_FreeValue(ctx, length);
    if (status < 0)
        goto fail;
    for (uint32_t i = 0; i < count; i++) {
        JSValue suite = JS_GetPropertyUint32(ctx, suites, i);
        if (JS_IsException(suite))
            goto fail;
        JSValue name = JS_GetPropertyStr(ctx, suite, "name");
        int failed = JS_IsException(name);
        if (!failed && JS_StrictEq(ctx, name, data[1])) {
            JSValue benches=JS_GetPropertyStr(ctx,suite,"benchmarks");
            JSValue count=JS_GetPropertyStr(ctx,benches,"length");uint32_t n=0;
            if(JS_ToUint32(ctx,&n,count)<0)failed=1;
            JS_FreeValue(ctx,count);
            for(uint32_t j=0;j<n&&!failed;j++) {
                JSValue bench=JS_GetPropertyUint32(ctx,benches,j);
                failed=JS_SetPropertyStr(ctx,bench,"deterministicIterations",JS_NewInt32(ctx,2))<0;
                failed|=JS_SetPropertyStr(ctx,bench,"minIterations",JS_NewInt32(ctx,2))<0;
                JS_FreeValue(ctx,bench);
            }
            JS_FreeValue(ctx,benches);
            if(!failed)failed = JS_SetPropertyUint32(ctx, filtered, matches++, JS_DupValue(ctx, suite)) < 0;
        }
        JS_FreeValue(ctx, name);
        JS_FreeValue(ctx, suite);
        if (failed)
            goto fail;
    }
    if (matches != 1) {
        JS_ThrowRangeError(ctx, "expected one Octane suite named %s; matched %u", selected_suite, matches);
        goto fail;
    }
    status = JS_SetPropertyStr(ctx, this_val, "suites", filtered);
    filtered = JS_UNDEFINED; /* Setter consumes the value, including on error. */
    if (status < 0)
        goto fail;
    JS_FreeValue(ctx, suites);
    return JS_Call(ctx, data[0], this_val, argc, argv);
fail:
    JS_FreeValue(ctx, suites);
    JS_FreeValue(ctx, filtered);
    return JS_EXCEPTION;
}

static int install_suite_filter(JSContext *ctx)
{
    JSValue global = JS_GetGlobalObject(ctx);
    JSValue suite = JS_GetPropertyStr(ctx, global, "BenchmarkSuite");
    JSValue data[] = {JS_UNDEFINED, JS_UNDEFINED};
    int status = -1;
    if (JS_IsException(suite))
        goto done;
    data[0] = JS_GetPropertyStr(ctx, suite, "RunSuites");
    if (JS_IsException(data[0]))
        goto done;
    data[1] = JS_NewString(ctx, selected_suite);
    if (JS_IsException(data[1]))
        goto done;
    JSValue wrapper = JS_NewCFunctionData(ctx, js_run_selected_suite, 2, 0, 2, data);
    if (!JS_IsException(wrapper))
        status = JS_SetPropertyStr(ctx, suite, "RunSuites", wrapper);
done:
    JS_FreeValue(ctx, data[0]); JS_FreeValue(ctx, data[1]);
    JS_FreeValue(ctx, suite); JS_FreeValue(ctx, global);
    return status;
}

static uint8_t *read_file(const char *path, size_t *size)
{
    FILE *f = fopen(path, "rb");
    uint8_t *data;
    long length;
    if (!f)
        return NULL;
    if (fseek(f, 0, SEEK_END) || (length = ftell(f)) < 0 || fseek(f, 0, SEEK_SET)) {
        fclose(f);
        return NULL;
    }
    data = malloc((size_t)length + 1);
    if (!data) {
        fclose(f);
        return NULL;
    }
    int failed = fread(data, 1, length, f) != (size_t)length;
    failed |= fclose(f) != 0;
    if (failed) {
        free(data);
        return NULL;
    }
    data[length] = 0;
    *size = length;
    return data;
}

static JSValue load_bytecode(JSContext *ctx, const char *name)
{
    char path[4096];
    size_t size;
    uint8_t *data;
    JSValue function;
    unsigned i;
    for (i = 0; i < sizeof(files) / sizeof(files[0]); i++) {
        if (!strcmp(name, files[i]))
            break;
    }
    if (i == sizeof(files) / sizeof(files[0]))
        return JS_ThrowTypeError(ctx, "non-Octane load rejected: %s", name);
    int path_length = snprintf(path, sizeof(path), "%s/%s.qbc", bytecode_dir, name);
    if (path_length < 0 || path_length >= (int)sizeof(path))
        return JS_ThrowTypeError(ctx, "bytecode path too long");
    data = read_file(path, &size);
    if (!data)
        return JS_ThrowTypeError(ctx, "cannot read bytecode: %s", path);
    function = JS_ReadObject(ctx, data, size, JS_READ_OBJ_BYTECODE);
    free(data);
    if (JS_IsException(function))
        return function;
    load_count++;
    return JS_EvalFunction(ctx, function);
}

static JSValue js_load(JSContext *ctx, JSValueConst this_val,
                       int argc, JSValueConst *argv)
{
    const char *name = JS_ToCString(ctx, argv[0]);
    JSValue value;
    (void)this_val;
    (void)argc;
    if (!name)
        return JS_EXCEPTION;
    value = load_bytecode(ctx, name);
    if (!JS_IsException(value) && selected_suite && !strcmp(name, "base.js") && install_suite_filter(ctx) < 0) {
        JS_FreeValue(ctx, value);
        value = JS_EXCEPTION;
    }
    JS_FreeCString(ctx, name);
    return value;
}

static JSValue js_now(JSContext *ctx, JSValueConst this_val,
                      int argc, JSValueConst *argv)
{
    struct timespec ts;
    (void)this_val;
    (void)argc;
    (void)argv;
    if (clock_gettime(CLOCK_MONOTONIC, &ts))
        return JS_ThrowInternalError(ctx, "clock_gettime failed");
    return JS_NewFloat64(ctx, ts.tv_sec * 1000.0 + ts.tv_nsec / 1000000.0);
}

/* Emscripten's shell adapter captures read without calling it for this suite. */
static JSValue js_read_rejected(JSContext *ctx, JSValueConst this_val,
                                int argc, JSValueConst *argv)
{
    (void)this_val;
    (void)argc;
    (void)argv;
    return JS_ThrowTypeError(ctx, "source-file read disabled in bytecode benchmark");
}

static int compile_files(JSContext *ctx, const char *source_dir, const char *output_dir)
{
    unsigned i;
    for (i = 0; i < sizeof(files) / sizeof(files[0]); i++) {
        char input[4096], output[4096];
        uint8_t *source, *data;
        size_t length, size;
        JSValue function;
        FILE *f;
        int input_length = snprintf(input, sizeof(input), "%s/%s", source_dir, files[i]);
        int output_length = snprintf(output, sizeof(output), "%s/%s.qbc", output_dir, files[i]);
        if (input_length < 0 || input_length >= (int)sizeof(input) ||
            output_length < 0 || output_length >= (int)sizeof(output))
            return 1;
        source = read_file(input, &length);
        if (!source) {
            fprintf(stderr, "cannot read %s\n", input);
            return 1;
        }
        function = JS_Eval(ctx, (char *)source, length, files[i],
                           JS_EVAL_TYPE_GLOBAL | JS_EVAL_FLAG_COMPILE_ONLY);
        free(source);
        if (JS_IsException(function)) {
            js_std_dump_error(ctx);
            return 1;
        }
        data = JS_WriteObject(ctx, &size, function, JS_WRITE_OBJ_BYTECODE);
        JS_FreeValue(ctx, function);
        if (!data) {
            js_std_dump_error(ctx);
            return 1;
        }
        f = fopen(output, "wb");
        if (!f) {
            js_free(ctx, data);
            return 1;
        }
        int failed = fwrite(data, 1, size, f) != size;
        failed |= fclose(f) != 0;
        js_free(ctx, data);
        if (failed)
            return 1;
        printf("compiled %s %zu\n", files[i], size);
    }
    return 0;
}

int main(int argc, char **argv)
{
    JSRuntime *rt;
    JSContext *ctx;
    JSValue global, performance, result;
    int status = 0;
    setvbuf(stdout, NULL, _IOLBF, 0);
    if (argc == 2 && !strcmp(argv[1], "--backend")) {
        puts(JS_GetInterpreterBackend());
        return 0;
    }
    if (!((argc == 4 && !strcmp(argv[1], "--compile")) ||
          ((argc == 3 || (argc == 5 && !strcmp(argv[3], "--suite") && argv[4][0])) && !strcmp(argv[1], "--run")))) {
        fprintf(stderr, "usage: %s --compile SOURCE_DIR OUTPUT_DIR | --run BYTECODE_DIR [--suite NAME] | --backend\n", argv[0]);
        return 2;
    }
    selected_suite = argc == 5 ? argv[4] : NULL;
    fprintf(stderr,"UNSCORED_DIAGNOSTIC fixed iterations=2 per benchmark, no warmup\n");
    rt = JS_NewRuntime();
    if (!rt)
        return 2;
    JS_SetMaxStackSize(rt, 8 * 1024 * 1024);
    js_std_init_handlers(rt);
    ctx = JS_NewContext(rt);
    if (!ctx) {
        js_std_free_handlers(rt);
        JS_FreeRuntime(rt);
        return 2;
    }
    if (!strcmp(argv[1], "--compile")) {
        status = compile_files(ctx, argv[2], argv[3]);
    } else {
        bytecode_dir = argv[2];
        js_std_add_helpers(ctx, 0, NULL);
        global = JS_GetGlobalObject(ctx);
        /* Do not expose the standard helper that can read/execute source files. */
        JSAtom atom = JS_NewAtom(ctx, "__loadScript");
        JS_DeleteProperty(ctx, global, atom, 0);
        JS_FreeAtom(ctx, atom);
        JS_SetPropertyStr(ctx, global, "load", JS_NewCFunction(ctx, js_load, "load", 1));
        JS_SetPropertyStr(ctx, global, "read", JS_NewCFunction(ctx, js_read_rejected, "read", 1));
        performance = JS_NewObject(ctx);
        JS_SetPropertyStr(ctx, performance, "now", JS_NewCFunction(ctx, js_now, "now", 0));
        JS_SetPropertyStr(ctx, global, "performance", performance);
        result = load_bytecode(ctx, "run.js");
        if (JS_IsException(result)) {
            js_std_dump_error(ctx);
            status = 1;
        }
        JS_FreeValue(ctx, result);
        if (!status) {
            result = JS_GetPropertyStr(ctx, global, "success");
            status = JS_ToBool(ctx, result) != 1;
            JS_FreeValue(ctx, result);
        }
        JS_FreeValue(ctx, global);
        js_std_loop(ctx);
        fprintf(stderr, "backend=%s bytecode_files_loaded=%u source_files_loaded=0\n",
                JS_GetInterpreterBackend(), load_count);
        if (selected_suite)
            fprintf(stderr, "selected_suite=%s\n", selected_suite);
        if (load_count != sizeof(files) / sizeof(files[0]))
            status = 1;
    }
    qjs_ic_work_dump();
    JS_FreeContext(ctx);
    js_std_free_handlers(rt);
    JS_FreeRuntime(rt);
    return status;
}
