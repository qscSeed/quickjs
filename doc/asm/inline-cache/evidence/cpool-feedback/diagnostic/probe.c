#define CONFIG_IC_TEST 1
#define JS_FreeRuntime diagnostic_free_runtime
#include "quickjs.c"
#undef JS_FreeRuntime
#undef malloc
#undef free
#undef realloc
void JS_FreeRuntime(JSRuntime *rt) {
    fprintf(stderr,"IC_STATS {\"shapes\":%llu,\"initial_hit\":%llu,\"initial_miss\":%llu,\"initial_evict\":%llu,\"named_load_miss\":%llu,\"named_store_miss\":%llu,\"keyed_load_miss\":%llu,\"keyed_store_miss\":%llu,\"transition_hit\":%llu}\n",
      (unsigned long long)rt->ic_shape_counter,(unsigned long long)diagnostic_initial_hit,(unsigned long long)diagnostic_initial_miss,(unsigned long long)diagnostic_initial_evict,
      (unsigned long long)js_ic_test_named_misses[0],(unsigned long long)js_ic_test_named_misses[1],
      (unsigned long long)js_ic_test_keyed_misses[0],(unsigned long long)js_ic_test_keyed_misses[1],(unsigned long long)js_ic_test_transition_hits);
    diagnostic_free_runtime(rt);
}
#include "driver.inc"
