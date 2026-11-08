from pathlib import Path
import subprocess,shutil,json
root=Path('/Users/wangyimin/workspace/meituan/quickjs');r=root.parent/'quickjs-ic-bench/arm64-execution-tuning-20261109';checks=[]
for name,source in [('pack',r/'padded/calls.S.inc'),('cleanpack',r/'clean/calls.S.inc')]:
 v=r/name;v.mkdir(exist_ok=True);s=source.read_text()
 def replace(a,b):
  global s
  assert a in s,a;s=s.replace(a,b,1)
 replace('    str x0, [sp, #JS_ASM_CHILD_SAVED_SP]\n    str x30, [sp, #JS_ASM_CHILD_CONTINUE]','    stp x0, x30, [sp, #JS_ASM_CHILD_SAVED_SP]\n    nop')
 replace('    str x28, [x14, #48]','    stp x28, x9, [x14, #48]')
 replace('    str x9, [x19, #JS_ASM_STATE_B]','    nop')
 replace('    str x5, [x19, #JS_ASM_ARGC]\n    str x6, [x19, #JS_ASM_ARGV]','    stp x5, x6, [x19, #JS_ASM_ARGC]\n    nop')
 replace('    str x0, [x19, #JS_ASM_STATE_VAR_REFS]','    stp x15, x0, [x19, #JS_ASM_STATE_SF]')
 replace('Ljs_refs_ready:\n    add x15, sp, #JS_ASM_CHILD_SF\n    str x15, [x19, #JS_ASM_STATE_SF]','Ljs_refs_ready:\n    nop\n    nop')
 replace('    str w5, [x15, #56]\n    ldrb w12, [x9, #JS_ASM_B_MODE]\n    str w12, [x15, #60]','    nop\n    ldrb w12, [x9, #JS_ASM_B_MODE]\n    stp w5, w12, [x15, #56]')
 replace('    ldr x27, [x9, #JS_ASM_B_CPOOL]\n    ldr x28, [x9, #JS_ASM_B_REALM]','    ldp x28, x27, [x9, #JS_ASM_B_REALM]\n    nop')
 (v/'calls.S.inc').write_text(s);entry=(root/'quickjs-asm-aarch64.S').read_text().replace('#include "quickjs-asm-calls.S.inc"',f'#include "{v}/calls.S.inc"');(v/'entry.S').write_text(entry)
 obj=v/'quickjs-asm-aarch64.o';subprocess.run(['clang','-g','-I'+str(root),'-DCONFIG_ASM_AARCH64','-c',str(v/'entry.S'),'-o',str(obj)],check=True)
 lib=v/'libquickjs.a';shutil.copy2(root/'libquickjs.a',lib);subprocess.run(['ar','rcs',str(lib),str(obj)],check=True)
 subprocess.run(['clang','-O2','-g',str(root/'tools/octane-focus.c'),str(lib),'-lm','-lpthread','-ldl','-o',str(r/f'bin/focus-{name}')],check=True)
 with (v/'validation.log').open('w') as f:
  for test in ['test_asm_js_calls','test_asm_raw','test_asm_refcount','test_asm_interrupt']:
   subprocess.run(['clang','-g',str(root/'.obj-arm64/tests'/(test+'.o')),str(lib),'-lm','-lpthread','-ldl','-o',str(v/test)],check=True)
   p=subprocess.run([str(v/test)],capture_output=True,text=True,timeout=90);f.write(p.stdout+p.stderr);assert p.returncode==0,(name,test,p.stderr);checks.append([name,test,p.returncode])
(r/'packing-validation.json').write_text(json.dumps(checks,indent=2)+'\n')
old=r.parent/'arm64-ras-js-calls-20261108'
for name in ['c','before']:shutil.copy2(old/f'bin/focus-{name}',r/f'bin/focus-{name}')
print('Packing variants validated',flush=True)
