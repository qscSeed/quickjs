/* Fixed heap, original trigger policy. Public GC timing plus phase diagnosis. */
#ifndef QJS_GC_SOURCE
#define QJS_GC_SOURCE "quickjs.c"
#endif
#include QJS_GC_SOURCE
#include <time.h>
static double clock_ms(clockid_t c) { struct timespec t; if(clock_gettime(c,&t)) abort(); return t.tv_sec*1000.0+t.tv_nsec/1e6; }
static size_t objects(JSRuntime *rt) { size_t n=0;struct list_head *e;list_for_each(e,&rt->gc_obj_list)n++;return n; }
int main(int argc,char **argv) {
 unsigned n=argc>1?strtoul(argv[1],NULL,10):100000;int diagnostic=argc>2&&!strcmp(argv[2],"phases");
 int one_root=argc>3&&!strcmp(argv[3],"one-root");
 if(!n||n%16)abort();JSRuntime *rt=JS_NewRuntime();JSContext *ctx=JS_NewContext(rt);if(!ctx)abort();
 JSValue *nodes=js_malloc(ctx,sizeof(*nodes)*n);if(!nodes)abort();
 for(unsigned i=0;i<n;i++){nodes[i]=JS_NewObject(ctx);if(JS_IsException(nodes[i]))abort();}
 for(unsigned i=0;i<n;i++){
  if(JS_SetPropertyStr(ctx,nodes[i],"self",JS_DupValue(ctx,nodes[i]))<0||JS_SetPropertyStr(ctx,nodes[i],"next",JS_DupValue(ctx,nodes[(i/16)*16+(i+1)%16]))<0||JS_SetPropertyStr(ctx,nodes[i],"number",JS_NewInt32(ctx,i))<0)abort();
 }
 for(unsigned i=0;i<n;i++)if((i/16)%2||(one_root&&i%16)){JS_FreeValue(ctx,nodes[i]);nodes[i]=JS_UNDEFINED;}
 size_t before=objects(rt),heap=rt->malloc_ctx.malloc_state.malloc_size,threshold=rt->malloc_gc_threshold;double cpu[5],wall[5];
 cpu[0]=clock_ms(CLOCK_THREAD_CPUTIME_ID);wall[0]=clock_ms(CLOCK_MONOTONIC);
 if(diagnostic){
  gc_remove_weak_objects(rt);cpu[1]=clock_ms(CLOCK_THREAD_CPUTIME_ID);wall[1]=clock_ms(CLOCK_MONOTONIC);
  gc_decref(rt);cpu[2]=clock_ms(CLOCK_THREAD_CPUTIME_ID);wall[2]=clock_ms(CLOCK_MONOTONIC);
  gc_scan(rt);cpu[3]=clock_ms(CLOCK_THREAD_CPUTIME_ID);wall[3]=clock_ms(CLOCK_MONOTONIC);
  gc_free_cycles(rt);
 } else JS_RunGC(rt);
 cpu[4]=clock_ms(CLOCK_THREAD_CPUTIME_ID);wall[4]=clock_ms(CLOCK_MONOTONIC);
 size_t after=objects(rt);if(before-after!=n/2)abort();
 printf("{\"nodes\":%u,\"gc_inline\":%d,\"diagnostic\":%d,\"objects_before\":%zu,\"objects_after\":%zu,\"heap_before\":%zu,\"threshold_before\":%zu,\"cpu_ms\":%.6f,\"wall_ms\":%.6f",n,QJS_ASM_GC_CHILDREN,diagnostic,before,after,heap,threshold,cpu[4]-cpu[0],wall[4]-wall[0]);
 if(diagnostic){printf(",\"phase_cpu_ms\":[%.6f,%.6f,%.6f,%.6f]",cpu[1]-cpu[0],cpu[2]-cpu[1],cpu[3]-cpu[2],cpu[4]-cpu[3]);}
 printf(",\"one_root\":%d}",one_root);puts("");for(unsigned i=0;i<n;i++)JS_FreeValue(ctx,nodes[i]);js_free(ctx,nodes);JS_RunGC(rt);JS_FreeContext(ctx);JS_FreeRuntime(rt);return 0;
}
