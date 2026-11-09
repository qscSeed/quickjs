from pathlib import Path
import subprocess,os,json
root=Path('/Users/wangyimin/workspace/meituan/quickjs');d=root.parent/'quickjs-ic-bench/arm64-cache-consumers2-20261109';v=d/'diagnostic';v.mkdir()
address='''    adrp x12, C_SYMBOL(qjs_cache_counts)@PAGE
    add x12, x12, C_SYMBOL(qjs_cache_counts)@PAGEOFF
'''
s=(root/'quickjs-asm-truthy.S.inc').read_text();s=s.replace('Lcache_lnot:\n','Lcache_lnot:\n'+address+'''    add w11, w1, #16
    ldr x13, [x12, w11, uxtw #3]
    add x13, x13, #1
    str x13, [x12, w11, uxtw #3]
''',1);(v/'truthy.S.inc').write_text(s)
def count(offset):return address+f'''    ldr x13, [x12, #{offset*8}]
    add x13, x13, #1
    str x13, [x12, #{offset*8}]
'''
s=(root/'quickjs-asm-cache-extra.S.inc').read_text();s=s.replace('Lcache_put_array_el:\n','Lcache_put_array_el:\n'+count(32),1);s=s.replace('    ldp x3, x4, [x9]\n',count(33)+'    ldp x3, x4, [x9]\n',1);(v/'cache-extra.S.inc').write_text(s)
s=(root/'quickjs-asm-aarch64.S').read_text().replace('#include "quickjs-asm-truthy.S.inc"',f'#include "{v}/truthy.S.inc"').replace('#include "quickjs-asm-cache-extra.S.inc"',f'#include "{v}/cache-extra.S.inc"');s='HIDDEN qjs_cache_counts\n'+s if False else s.replace('HIDDEN js_asm_run\n','HIDDEN js_asm_run\nHIDDEN qjs_cache_counts\n',1);(v/'entry.S').write_text(s)
(v/'counts.c').write_text('''#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <inttypes.h>
uint64_t qjs_cache_counts[40];
static void __attribute__((destructor)) dump(void) {
 const char *p=getenv("QJS_CACHE_COUNTS"); if(!p)return;
 FILE *f=fopen(p,"w");if(!f)return;
 for(int i=0;i<32;i++) if(qjs_cache_counts[i]) fprintf(f,"lnot-tag %d %" PRIu64 "\\n",i-16,qjs_cache_counts[i]);
 fprintf(f,"store-enter %" PRIu64 "\\nstore-inbounds %" PRIu64 "\\n",qjs_cache_counts[32],qjs_cache_counts[33]);fclose(f);
}
''')
obj=v/'assembly.o';subprocess.run(['clang','-g','-I'+str(root),'-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE','-c',str(v/'entry.S'),'-o',str(obj)],check=True);exe=v/'focus';subprocess.run(['clang','-O2','-g',str(root.parent/'quickjs-ic-bench/arm64-cached-fields-20261109/property-focus.c'),str(v/'counts.c'),str(obj),str(root/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(exe)],check=True)
for case,n,w in [('raytrace',100,5),('navier-stokes',60,5),('regexp',20,2),('box2d',40,5)]:
 p=subprocess.run([str(exe),str(root.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode'),case,str(n),str(w)],capture_output=True,text=True,env={**os.environ,'TZ':'UTC','QJS_CACHE_COUNTS':str(v/(case+'.txt'))},timeout=120);(v/(case+'.log')).write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr;print(case,(v/(case+'.txt')).read_text(),flush=True)
