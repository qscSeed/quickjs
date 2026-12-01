from pathlib import Path
import subprocess,json,re
R=Path.cwd();D=R/'.obj-ic-prefix/diagnostic';D.mkdir(exist_ok=True)
def run(a,**kw):return subprocess.run(list(map(str,a)),check=True,**kw)
driver=(R/'tools/octane-bytecode.c').read_text()
a='    JSValue suites = JS_GetPropertyStr(ctx, this_val, "suites");'
b='''    JSValue config=JS_GetPropertyStr(ctx,this_val,"config");
    JS_SetPropertyStr(ctx,config,"doWarmup",JS_FALSE);
    JS_SetPropertyStr(ctx,config,"doDeterministic",JS_TRUE);
    JS_FreeValue(ctx,config);
'''+a
driver=driver.replace(a,b)
a='''        if (!failed && JS_StrictEq(ctx, name, data[1]))
            failed = JS_SetPropertyUint32(ctx, filtered, matches++, JS_DupValue(ctx, suite)) < 0;'''
b='''        if (!failed && JS_StrictEq(ctx, name, data[1])) {
            JSValue benches=JS_GetPropertyStr(ctx,suite,"benchmarks");
            JSValue bench=JS_GetPropertyUint32(ctx,benches,0);
            JS_SetPropertyStr(ctx,bench,"deterministicIterations",JS_NewInt32(ctx,32));
            JS_SetPropertyStr(ctx,bench,"minIterations",JS_NewInt32(ctx,32));
            JS_FreeValue(ctx,bench);JS_FreeValue(ctx,benches);
            failed = JS_SetPropertyUint32(ctx, filtered, matches++, JS_DupValue(ctx, suite)) < 0;
        }'''
assert a in driver;driver=driver.replace(a,b)
driver=driver.replace('#include "../quickjs.h"','#include "quickjs.h"').replace('#include "../quickjs-libc.h"','#include "quickjs-libc.h"')
(D/'driver.inc').write_text(driver)
wrapper='''#define CONFIG_IC_TEST 1
#define JS_FreeRuntime diagnostic_free_runtime
#include "quickjs.c"
#undef JS_FreeRuntime
#undef malloc
#undef free
#undef realloc
void JS_FreeRuntime(JSRuntime *rt) {
    fprintf(stderr,"IC_STATS {\\"shapes\\":%llu,\\"initial_hit\\":%llu,\\"initial_miss\\":%llu,\\"initial_evict\\":%llu,\\"named_load_miss\\":%llu,\\"named_store_miss\\":%llu,\\"keyed_load_miss\\":%llu,\\"keyed_store_miss\\":%llu,\\"transition_hit\\":%llu}\\n",
      (unsigned long long)rt->ic_shape_counter,(unsigned long long)diagnostic_initial_hit,(unsigned long long)diagnostic_initial_miss,(unsigned long long)diagnostic_initial_evict,
      (unsigned long long)js_ic_test_named_misses[0],(unsigned long long)js_ic_test_named_misses[1],
      (unsigned long long)js_ic_test_keyed_misses[0],(unsigned long long)js_ic_test_keyed_misses[1],(unsigned long long)js_ic_test_transition_hits);
    diagnostic_free_runtime(rt);
}
#include "driver.inc"
'''
# C string escapes belong to C, not shell substitution.
(D/'probe.c').write_text(wrapper)
for version in ['parent','current']:
 p=D/version;p.mkdir(exist_ok=True)
 for name in ['quickjs.c','quickjs-ic-runtime.inc','quickjs-asm-layout.inc','quickjs-asm-layout.h','quickjs-ic-initial.inc','quickjs-asm-bridge.inc','quickjs-asm.h']:
  data=subprocess.check_output(['git','show','8d29660:'+name],text=True) if version=='parent' else (R/name).read_text()
  if name=='quickjs-ic-initial.inc':
   data='static uint64_t diagnostic_initial_hit, diagnostic_initial_miss, diagnostic_initial_evict;\n'+data
   data=data.replace('''        if (entries[i].identity && entries[i].proto == proto)
            return entries[i].identity;''','''        if (entries[i].identity && entries[i].proto == proto) {
            diagnostic_initial_hit++;return entries[i].identity;
        }''')
   data=data.replace('    if (empty == JS_IC_INITIAL_WAYS) {','    diagnostic_initial_miss++;\n    if (empty == JS_IC_INITIAL_WAYS) {\n        diagnostic_initial_evict++;')
  (p/name).write_text(data)
 for mode in ['plain','tos']:
  flags=['-O2','-g','-Wall','-Werror','-I'+str(p),'-I'+str(R),'-I'+str(D),'-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']
  if mode=='tos':flags+=['-DCONFIG_ASM_TOS_CACHE']
  binary=p/mode
  run(['clang',*flags,D/'probe.c',(R/'.obj-ic-transitions' if version=='parent' else R/'.obj-ic-prefix')/mode/'libquickjs.a','-lm','-lpthread','-ldl','-o',binary])
rows=[]
for iteration in range(4):
 for mode in ['plain','tos']:
  for version in ['parent','current']:
   command=[D/version/mode,'--run',R/'.obj-ic-vector/plain/bytecode','--suite','Richards']
   p=run(command,capture_output=True,text=True,timeout=90)
   (D/f'{iteration+1}-{mode}-{version}.log').write_text(p.stdout+p.stderr)
   m=re.search(r'^IC_STATS (.+)$',p.stderr,re.M);assert m,p.stderr
   row=dict(iteration=iteration+1,mode=mode,version=version,stats=json.loads(m[1]));rows.append(row);print(row,flush=True)
(D/'results.json').write_text(json.dumps(dict(scope='UNSCORED: 32 deterministic Richards runs, no warmup, same 21 bytecodes; C miss/initial-cache counters only',rows=rows),indent=2)+'\n')
