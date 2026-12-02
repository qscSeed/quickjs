from pathlib import Path
import subprocess,json,hashlib,shutil
R=Path.cwd();D=R/'.obj-ic-autoinit/box-diagnostic'
wrapper=r"""#define CONFIG_IC_TEST 1
#define JS_FreeRuntime diagnostic_free_runtime
#include "quickjs.c"
#undef JS_FreeRuntime
#undef malloc
#undef free
#undef realloc
void JS_FreeRuntime(JSRuntime *rt) {
 fprintf(stderr,"IC_STATS {\"shapes\":%llu,\"initial_hit\":%llu,\"initial_miss\":%llu,\"initial_evict\":%llu,\"named_load_miss\":%llu,\"named_store_miss\":%llu,\"keyed_load_miss\":%llu,\"keyed_store_miss\":%llu,\"transition_hit\":%llu}\n",
 (unsigned long long)rt->ic_shape_counter,(unsigned long long)diagnostic_initial_hit,(unsigned long long)diagnostic_initial_miss,(unsigned long long)diagnostic_initial_evict,
 (unsigned long long)js_ic_test_named_misses[0],(unsigned long long)js_ic_test_named_misses[1],(unsigned long long)js_ic_test_keyed_misses[0],(unsigned long long)js_ic_test_keyed_misses[1],(unsigned long long)js_ic_test_transition_hits);
 diagnostic_free_runtime(rt);
}
"""
(D/'engine.c').write_text(wrapper)
for version in ['parent','current']:
 p=D/version;p.mkdir(exist_ok=True)
 for name in ['quickjs.c','quickjs-ic-runtime.inc','quickjs-asm-layout.inc','quickjs-asm-layout.h','quickjs-ic-initial.inc','quickjs-asm-bridge.inc','quickjs-asm.h']:
  data=subprocess.check_output(['git','show','4e989bc:'+name],text=True) if version=='parent' else (R/name).read_text()
  if name=='quickjs-ic-initial.inc':
   data='static uint64_t diagnostic_initial_hit, diagnostic_initial_miss, diagnostic_initial_evict;\n'+data
   before="""        if (entries[i].identity && entries[i].proto == proto)
            return entries[i].identity;"""
   after="""        if (entries[i].identity && entries[i].proto == proto) {
            diagnostic_initial_hit++;return entries[i].identity;
        }"""
   assert before in data;data=data.replace(before,after)
   before='    if (empty == JS_IC_INITIAL_WAYS) {';assert before in data
   data=data.replace(before,'    diagnostic_initial_miss++;\n    if (empty == JS_IC_INITIAL_WAYS) {\n        diagnostic_initial_evict++;')
  (p/name).write_text(data)
 for mode in ['plain','tos']:
  flags=['-O2','-g','-Wall','-Werror','-I'+str(p),'-I'+str(R),'-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']
  if mode=='tos':flags+=['-DCONFIG_ASM_TOS_CACHE']
  core=p/(mode+'.o');subprocess.run(['clang',*flags,'-c',str(D/'engine.c'),'-o',str(core)],check=True)
  source=R/('.obj-ic-probe-counts' if version=='parent' else '.obj-ic-autoinit-counts')
  subprocess.run(['clang','-fprofile-instr-generate',str(source/'fixed-driver.o'),str(core),str(source/mode/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(p/mode)],check=True)
  print('BUILT',version,mode,flush=True)
