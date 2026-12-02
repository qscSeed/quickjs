#define CONFIG_ASM_TYPED_STORE_TEST 1
#include "../quickjs.c"
void qjs_ic_work_checkpoint(void)
{
    js_asm_test_get_key_calls = 0;
    js_asm_test_set_key_calls = 0;
}
void qjs_ic_work_dump(void)
{
    fprintf(stderr, "COUNTS {\"get_key\":%u,\"set_key\":%u}\n",
            js_asm_test_get_key_calls, js_asm_test_set_key_calls);
}
