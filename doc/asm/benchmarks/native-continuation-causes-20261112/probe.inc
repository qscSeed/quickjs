/* Diagnostic only: the workload bytecode is unchanged. Records are buffered
 * until after benchmark timing. No JS runtime/GC policy is changed. */
#include <stdint.h>
#include <math.h>
#define DIAG_CAPACITY 32768
struct DiagPoint { double wall, cpu; int phase; };
struct DiagGC { double begin, end, cpu_begin, cpu_end; size_t size, threshold, after; int phase; };
static struct DiagPoint diag_points[DIAG_CAPACITY];
static struct DiagGC diag_gc[4096];
static unsigned diag_count, diag_gc_count;
static int diag_active, diag_phase, diag_overflow;
static int diag_samples;
static double diag_squares, diag_rms;
static double diag_clock(clockid_t clock) {
    struct timespec ts;
    if (clock_gettime(clock, &ts)) { perror("diagnostic clock"); abort(); }
    return ts.tv_sec * 1000.0 + ts.tv_nsec / 1000000.0;
}
static void diag_point(double wall) {
    if (!diag_active) return;
    if (diag_count == DIAG_CAPACITY) { diag_overflow = 1; return; }
    diag_points[diag_count++] = (struct DiagPoint){wall,diag_clock(CLOCK_THREAD_CPUTIME_ID),diag_phase};
}
/* Only the separately instrumented C library calls these functions. */
void qjs_splay_gc_begin(size_t size, size_t threshold) {
    if (diag_gc_count == 4096) { diag_overflow = 1; return; }
    struct DiagGC *g = &diag_gc[diag_gc_count];
    *g = (struct DiagGC){.begin=diag_clock(CLOCK_MONOTONIC), .cpu_begin=diag_clock(CLOCK_THREAD_CPUTIME_ID),
        .size=size, .threshold=threshold, .phase=diag_active ? diag_phase : 0};
}
void qjs_splay_gc_end(size_t after) {
    if (diag_gc_count == 4096) return;
    struct DiagGC *g = &diag_gc[diag_gc_count++];
    g->end=diag_clock(CLOCK_MONOTONIC);g->cpu_end=diag_clock(CLOCK_THREAD_CPUTIME_ID);g->after=after;
}
/* Score boundaries bracket whole-suite setup/warmup/measurement/teardown.
 * Marks and GC records are buffered; no file IO occurs during timing. */
struct DiagMark { double wall, cpu; unsigned gc_count; char text[96]; };
static struct DiagMark diag_marks[64];
static unsigned diag_mark_count;
static void diag_mark(JSContext *ctx, JSValueConst value) {
    const char *text=JS_ToCString(ctx,value);if (!text) {diag_overflow=1;return;}
    if (strchr(text,':') && diag_mark_count<64) {
        struct DiagMark *m=&diag_marks[diag_mark_count++];
        m->wall=diag_clock(CLOCK_MONOTONIC);m->cpu=diag_clock(CLOCK_THREAD_CPUTIME_ID);
        m->gc_count=diag_gc_count;snprintf(m->text,sizeof(m->text),"%s",text);
    }
    JS_FreeCString(ctx,text);
}
static JSValue diag_wrap(JSContext *ctx, JSValueConst this_val, int argc,
                          JSValueConst *argv, int magic, JSValue *data) {
    if (magic==4) {
        JSValue result=JS_Call(ctx,data[0],this_val,argc,argv);
        if (argc>0 && !JS_IsException(result)) diag_mark(ctx,argv[0]);
        return result;
    }
    int saved=diag_phase;
    if (magic==1) {
        /* Causal control, never an accepted Octane score: collect preceding
         * garbage and align the initial GC threshold before Splay starts its
         * own clock. The normal diagnostic leaves policy unchanged. */
        const char *reset=getenv("QJS_SPLAY_RESET_GC");
        if (reset) {
            JSRuntime *rt=JS_GetRuntime(ctx);
            JS_RunGC(rt);
            JS_SetGCThreshold(rt,(size_t)strtoull(reset,NULL,10));
        }
        diag_count=0;diag_active=1;diag_phase=1;
    }
    if (magic==2 && diag_active) diag_phase=(argc>1 && !JS_IsUndefined(argv[1]) && !JS_IsNull(argv[1])) ? 3 : 2;
    JSValue result=JS_Call(ctx,data[0],this_val,argc,argv);
    if (magic==1) diag_phase=4;
    if (magic==2 && diag_active) diag_phase=saved;
    if (magic==3) {
        JSValue global=JS_GetGlobalObject(ctx);
        JSValue count=JS_GetPropertyStr(ctx,global,"splaySamples");
        JSValue squares=JS_GetPropertyStr(ctx,global,"splaySumOfSquaredPauses");
        if (JS_IsException(result) || JS_ToInt32(ctx,&diag_samples,count)<0 ||
            JS_ToFloat64(ctx,&diag_squares,squares)<0 || JS_ToFloat64(ctx,&diag_rms,result)<0) diag_overflow=1;
        JS_FreeValue(ctx,count);JS_FreeValue(ctx,squares);JS_FreeValue(ctx,global);
        diag_active=0;
    }
    return result;
}
static int diag_method(JSContext *ctx, JSValueConst object, const char *name, int magic) {
    JSValue original=JS_GetPropertyStr(ctx,object,name);
    if (JS_IsException(original)) return -1;
    JSValue wrapper=JS_NewCFunctionData(ctx,diag_wrap,2,magic,1,&original);
    JS_FreeValue(ctx,original);
    if (JS_IsException(wrapper)) return -1;
    return JS_SetPropertyStr(ctx,object,name,wrapper);
}
static int diag_loaded(JSContext *ctx, const char *name) {
    if (!getenv("QJS_SPLAY_DIAG")) return 0;
    JSValue global=JS_GetGlobalObject(ctx);
    JSValue suite=JS_GetPropertyStr(ctx,global,"BenchmarkSuite");
    int ret=0;
    if (!strcmp(name,"base.js")) {
        JSValue proto=JS_GetPropertyStr(ctx,suite,"prototype");
        ret=diag_method(ctx,proto,"RunSingleBenchmark",2);JS_FreeValue(ctx,proto);
        if (ret>=0) ret=diag_method(ctx,global,"print",4);
    } else if (!strcmp(name,"splay.js")) {
        JSValue suites=JS_GetPropertyStr(ctx,suite,"suites");
        JSValue length=JS_GetPropertyStr(ctx,suites,"length");uint32_t n=0;
        if (JS_ToUint32(ctx,&n,length)<0 || !n) ret=-1;
        else {
            JSValue last=JS_GetPropertyUint32(ctx,suites,n-1);
            JSValue benches=JS_GetPropertyStr(ctx,last,"benchmarks");
            JSValue bench=JS_GetPropertyUint32(ctx,benches,0);
            if (diag_method(ctx,bench,"Setup",1)<0 || diag_method(ctx,bench,"rmsResult",3)<0) ret=-1;
            JS_FreeValue(ctx,bench);JS_FreeValue(ctx,benches);JS_FreeValue(ctx,last);
        }
        JS_FreeValue(ctx,length);JS_FreeValue(ctx,suites);
    }
    JS_FreeValue(ctx,suite);JS_FreeValue(ctx,global);return ret;
}
static int diag_dump(void) {
    const char *path=getenv("QJS_SPLAY_DIAG");if (!path) return 0;
    FILE *f=fopen(path,"w");if (!f) return -1;
    fprintf(f,"{\"schema\":1,\"overflow\":%d,\"samples\":%d,\"squares\":%.17g,\"reported_rms\":%.17g,\"points\":[",diag_overflow,diag_samples,diag_squares,diag_rms);
    for (unsigned i=0;i<diag_count;i++) {
        struct DiagPoint *p=&diag_points[i];
        fprintf(f,"%s[%.17g,%.17g,%d]",i ? ",":"",p->wall,p->cpu,p->phase);
    }
    fprintf(f,"],\"gc\":[");
    for (unsigned i=0;i<diag_gc_count;i++) {
        struct DiagGC *g=&diag_gc[i];
        fprintf(f,"%s{\"begin\":%.17g,\"end\":%.17g,\"cpu_begin\":%.17g,\"cpu_end\":%.17g,\"phase\":%d,\"size\":%zu,\"threshold\":%zu,\"after\":%zu}",i ? ",":"",g->begin,g->end,g->cpu_begin,g->cpu_end,g->phase,g->size,g->threshold,g->after);
    }
    fprintf(f,"],\"marks\":[");
    for (unsigned i=0;i<diag_mark_count;i++) {
        struct DiagMark *m=&diag_marks[i];
        /* Octane's fixed metric labels contain no JSON escapes. */
        fprintf(f,"%s{\"wall\":%.17g,\"cpu\":%.17g,\"gc_count\":%u,\"text\":\"%s\"}",i ? ",":"",m->wall,m->cpu,m->gc_count,m->text);
    }
    fprintf(f,"]}\n");int ret=fclose(f);return ret || diag_overflow ? -1 : 0;
}
