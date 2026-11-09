/* Isolated-suite diagnostic. Original serialized Octane functions, warmup and
 * scoring; final acceptance still uses the complete 21-input runner. */
#define main octane_full_main
#include "octane-bytecode.c"
#undef main

static int suite_failed, result_count;
static JSValue notify_result(JSContext *ctx, JSValueConst receiver,
                             int argc, JSValueConst *argv)
{
    const char *name = JS_ToCString(ctx, argv[0]);
    const char *score = JS_ToCString(ctx, argv[1]);
    if (!name || !score) {
        JS_FreeCString(ctx, name);
        JS_FreeCString(ctx, score);
        return JS_EXCEPTION;
    }
    printf("%s: %s\n", name, score);
    result_count++;
    JS_FreeCString(ctx, name);
    JS_FreeCString(ctx, score);
    return JS_UNDEFINED;
}
static JSValue notify_error(JSContext *ctx, JSValueConst receiver,
                            int argc, JSValueConst *argv)
{
    suite_failed = 1;
    const char *name = JS_ToCString(ctx, argv[0]);
    const char *error = JS_ToCString(ctx, argv[1]);
    fprintf(stderr, "%s: %s\n", name ? name : "?", error ? error : "?");
    JS_FreeCString(ctx, name);
    JS_FreeCString(ctx, error);
    return JS_UNDEFINED;
}
int main(int argc, char **argv)
{
    static const struct {
        const char *name, *module, *extra1, *extra2;
        int results;
    } cases[] = {
        {"Richards", "richards.js", NULL, NULL, 1},
        {"DeltaBlue", "deltablue.js", NULL, NULL, 1},
        {"Crypto", "crypto.js", NULL, NULL, 1},
        {"RayTrace", "raytrace.js", NULL, NULL, 1},
        {"EarleyBoyer", "earley-boyer.js", NULL, NULL, 1},
        {"RegExp", "regexp.js", NULL, NULL, 1},
        {"Splay", "splay.js", NULL, NULL, 2},
        {"NavierStokes", "navier-stokes.js", NULL, NULL, 1},
        {"PdfJS", "pdfjs.js", NULL, NULL, 1},
        {"Mandreel", "mandreel.js", NULL, NULL, 2},
        {"Gameboy", "gbemu-part1.js", "gbemu-part2.js", NULL, 1},
        {"CodeLoad", "code-load.js", NULL, NULL, 1},
        {"Box2D", "box2d.js", NULL, NULL, 1},
        {"zlib", "zlib.js", "zlib-data.js", NULL, 1},
        {"Typescript", "typescript.js", "typescript-input.js", "typescript-compiler.js", 1},
    };
    unsigned selected;
    if (argc != 3 && argc != 4) {
        fprintf(stderr, "usage: %s BYTECODE_DIR SUITE [REPEAT]\n", argv[0]);
        return 2;
    }
    for (selected = 0; selected < sizeof(cases)/sizeof(cases[0]); selected++)
        if (!strcmp(cases[selected].name, argv[2])) break;
    if (selected == sizeof(cases)/sizeof(cases[0])) return 2;
    int repeat = argc == 4 ? atoi(argv[3]) : 1;
    if (repeat < 1 || repeat > 10000) return 2;
    setvbuf(stdout, NULL, _IOLBF, 0);
    JSRuntime *rt = JS_NewRuntime();
    if (!rt) return 2;
    JS_SetMaxStackSize(rt, 8 * 1024 * 1024);
    js_std_init_handlers(rt);
    JSContext *ctx = JS_NewContext(rt);
    if (!ctx) {js_std_free_handlers(rt);JS_FreeRuntime(rt);return 2;}
    bytecode_dir = argv[1];
    js_std_add_helpers(ctx, 0, NULL);
    JSValue global = JS_GetGlobalObject(ctx);
    JSAtom atom = JS_NewAtom(ctx, "__loadScript");
    JS_DeleteProperty(ctx, global, atom, 0);
    JS_FreeAtom(ctx, atom);
    JS_SetPropertyStr(ctx, global, "load", JS_NewCFunction(ctx, js_load, "load", 1));
    JS_SetPropertyStr(ctx, global, "read", JS_NewCFunction(ctx, js_read_rejected, "read", 1));
    JSValue performance = JS_NewObject(ctx);
    JS_SetPropertyStr(ctx, performance, "now", JS_NewCFunction(ctx, js_now, "now", 0));
    JS_SetPropertyStr(ctx, global, "performance", performance);
    const char *modules[] = {"base.js", cases[selected].module,
                            cases[selected].extra1, cases[selected].extra2};
    for (unsigned i = 0; i < sizeof(modules)/sizeof(modules[0]); i++) {
        if (!modules[i]) continue;
        JSValue value = load_bytecode(ctx, modules[i]);
        if (JS_IsException(value)) {js_std_dump_error(ctx);suite_failed=1;}
        JS_FreeValue(ctx, value);
        if (suite_failed) break;
    }
    JSValue suites = JS_GetPropertyStr(ctx, global, "BenchmarkSuite");
    JSValue run = JS_GetPropertyStr(ctx, suites, "RunSuites");
    JSValue runner = JS_NewObject(ctx);
    JS_SetPropertyStr(ctx, runner, "NotifyResult", JS_NewCFunction(ctx, notify_result, "NotifyResult", 2));
    JS_SetPropertyStr(ctx, runner, "NotifyError", JS_NewCFunction(ctx, notify_error, "NotifyError", 2));
    for (int i = 0; i < repeat && !suite_failed; i++) {
        JSValue result = JS_Call(ctx, run, suites, 1, &runner);
        if (JS_IsException(result)) {js_std_dump_error(ctx);suite_failed=1;}
        JS_FreeValue(ctx, result);
    }
    JS_FreeValue(ctx, runner);
    JS_FreeValue(ctx, run);
    JS_FreeValue(ctx, suites);
    JS_FreeValue(ctx, global);
    js_std_loop(ctx);
    fprintf(stderr, "backend=%s suite=%s bytecode_files_loaded=%u source_files_loaded=0 results=%d success=%d\n",
            JS_GetInterpreterBackend(), argv[2], load_count, result_count,
            !suite_failed && result_count == cases[selected].results * repeat);
    JS_FreeContext(ctx);
    js_std_free_handlers(rt);
    JS_FreeRuntime(rt);
    return suite_failed || result_count != cases[selected].results * repeat;
}
