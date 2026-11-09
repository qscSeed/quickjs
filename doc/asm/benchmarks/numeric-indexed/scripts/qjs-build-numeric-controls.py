from pathlib import Path
import subprocess,shutil,json,re
root=Path('/Users/wangyimin/workspace/meituan/quickjs');r=root.parent/'quickjs-ic-bench/arm64-numeric-paths-20261109';old=(r/'baseline/quickjs-asm-arithmetic.S.inc').read_text();new=(root/'quickjs-asm-arithmetic.S.inc').read_text();cache=(root/'quickjs-asm-tos.S.inc').read_text();checks=[]
legacy=''
for op,nextop in [('div','mod'),('neg','not')]:
 block=old[old.index(f'Larith_{op}:\n'):old.index(f'Larith_{nextop}:\n')];block=block[:block.rindex('    ARITH_SLOW ')];legacy+=block.replace(f'Larith_{op}',f'Larith_legacy_{op}')+'\n'
for name in ['control','div','neg','both']:
 v=r/name;v.mkdir(exist_ok=True);s=new.replace('.purgem ARITH_INTS','/* Layout-matched legacy controls, not production. */\n'+legacy+'\n.purgem ARITH_INTS',1);t=cache
 for op in ['div','neg']:
  if name not in [op,'both']:
   first='    ldur x9, [x21, #-24]' if op=='div' else '    ldur x9, [x21, #-8]'
   s=s.replace(f'Larith_{op}:\n'+first,f'Larith_{op}:\n    b Larith_legacy_{op}',1)
   t=t.replace(f'    .quad Lcache_{op}\n',f'    .quad Lcache_spill_{op}\n',1)
 (v/'arithmetic.S.inc').write_text(s);(v/'tos.S.inc').write_text(t)
 entry=(root/'quickjs-asm-aarch64.S').read_text().replace('#include "quickjs-asm-arithmetic.S.inc"',f'#include "{v}/arithmetic.S.inc"').replace('#include "quickjs-asm-tos.S.inc"',f'#include "{v}/tos.S.inc"');(v/'entry.S').write_text(entry)
 obj=v/'quickjs-asm-aarch64.o';subprocess.run(['clang','-g','-I'+str(root),'-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE','-c',str(v/'entry.S'),'-o',str(obj)],check=True)
 lib=v/'libquickjs.a';shutil.copy2(root/'libquickjs.a',lib);subprocess.run(['ar','rcs',str(lib),str(obj)],check=True)
 for source,out in [(str(root/'tools/octane-bytecode.c'),f'octane-{name}'),(str(r.parent/'arm64-cached-fields-20261109/property-focus.c'),f'focus-{name}')]:
  subprocess.run(['clang','-O2','-g',source,str(lib),'-lm','-lpthread','-ldl','-o',str(r/'bin'/out)],check=True)
 with (v/'validation.log').open('w') as f:
  for test in ['test_asm_js_calls','test_asm_raw','test_asm_refcount','test_asm_interrupt']:
   subprocess.run(['clang','-g',str(root/'.obj-arm64/tests'/(test+'.o')),str(lib),'-lm','-lpthread','-ldl','-o',str(v/test)],check=True)
   p=subprocess.run([str(v/test)],capture_output=True,text=True,timeout=90);f.write(p.stdout+p.stderr);assert p.returncode==0,(name,test,p.stderr);checks.append([name,test,p.returncode,p.stdout])
 sym=subprocess.check_output(['nm','-n',str(r/f'bin/octane-{name}')],text=True);(v/'symbols.txt').write_text(sym)
 if name=='control':symbols=sym
 else:assert sym==symbols,'handler addresses changed'
(r/'control-validation.json').write_text(json.dumps(checks,indent=2)+'\n')
for label,lib in [('previous',r/'baseline/libquickjs.a'),('before',r.parent/'arm64-gap-validation-20261108/base/libquickjs.a')]:
 subprocess.run(['clang','-O2','-g',str(r.parent/'arm64-cached-fields-20261109/property-focus.c'),str(lib),'-lm','-lpthread','-ldl','-o',str(r/f'bin/focus-{label}')],check=True)
(r/'backend-c.c').write_text('const char *JS_GetInterpreterBackend(void){return "c";}\n')
subprocess.run(['clang','-O2','-g',str(r.parent/'arm64-cached-fields-20261109/property-focus.c'),str(r/'backend-c.c'),str(root/'.obj-original/source/libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(r/'bin/focus-c')],check=True)
print('Numeric controls validated; common C core, matched symbol addresses; frozen C/earlier/current comparators built',flush=True)
