/* Diagnostic fixed work, unchanged serialized Octane functions; no score. */
#define main octane_full_main
#include "/Users/wangyimin/workspace/meituan/quickjs/tools/octane-bytecode.c"
#undef main
#include <errno.h>
static int call(JSContext *ctx, JSValue fn, JSValue receiver) {
 JSValue v=JS_Call(ctx,fn,receiver,0,NULL);int fail=JS_IsException(v);
 if(fail)js_std_dump_error(ctx);JS_FreeValue(ctx,v);return fail;
}
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+t.tv_nsec*1e-9;}
int main(int argc,char **argv){
 if(argc!=5)return 2;
 if(strcmp(argv[2],"raytrace")&&strcmp(argv[2],"regexp")&&strcmp(argv[2],"splay")&&strcmp(argv[2],"navier-stokes")&&strcmp(argv[2],"box2d"))return 2;
 char *end;errno=0;long count=strtol(argv[3],&end,10);if(errno||*end||count<1||count>10000000)return 2;
 long warm=strtol(argv[4],&end,10);if(errno||*end||warm<0||warm>10000000)return 2;
 JSRuntime *rt=JS_NewRuntime();JS_SetMaxStackSize(rt,8*1024*1024);JSContext *ctx=JS_NewContext(rt);bytecode_dir=argv[1];
 char name[64];snprintf(name,sizeof(name),"%s.js",argv[2]);const char *files[]={"base.js",name};int fail=0;
 for(int i=0;i<2;i++){JSValue v=load_bytecode(ctx,files[i]);fail=JS_IsException(v);if(fail)js_std_dump_error(ctx);JS_FreeValue(ctx,v);if(fail)return 1;}
 JSValue global=JS_GetGlobalObject(ctx),bs=JS_GetPropertyStr(ctx,global,"BenchmarkSuite"),rng=JS_GetPropertyStr(ctx,bs,"ResetRNG");fail=call(ctx,rng,bs);
 JSValue suites=JS_GetPropertyStr(ctx,bs,"suites"),suite=JS_GetPropertyUint32(ctx,suites,0),benches=JS_GetPropertyStr(ctx,suite,"benchmarks"),bench=JS_GetPropertyUint32(ctx,benches,0);
 JSValue setup=JS_GetPropertyStr(ctx,bench,"Setup"),run=JS_GetPropertyStr(ctx,bench,"run"),teardown=JS_GetPropertyStr(ctx,bench,"TearDown");
 if(!fail)fail=call(ctx,setup,bench);
 for(long i=0;i<warm&&!fail;i++)fail=call(ctx,run,bench);
 double start=now();for(long i=0;i<count&&!fail;i++)fail=call(ctx,run,bench);double elapsed=now()-start;
 if(!fail)fail=call(ctx,teardown,bench);
 printf("backend=%s suite=%s iterations=%ld warmup=%ld seconds=%.9f ns_per_iteration=%.3f bytecode_files_loaded=%u source_files_loaded=0 success=%d\n",JS_GetInterpreterBackend(),argv[2],count,warm,elapsed,elapsed*1e9/count,load_count,!fail);
 JSValue values[]={teardown,run,setup,bench,benches,suite,suites,rng,bs,global};for(unsigned i=0;i<sizeof(values)/sizeof(values[0]);i++)JS_FreeValue(ctx,values[i]);JS_FreeContext(ctx);JS_FreeRuntime(rt);return fail;
}
