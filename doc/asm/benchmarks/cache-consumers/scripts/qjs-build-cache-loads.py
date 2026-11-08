from pathlib import Path
import subprocess,shutil,json
root=Path('/Users/wangyimin/workspace/meituan/quickjs');prior=root.parent/'quickjs-ic-bench/arm64-cached-fields-20261109';r=root.parent/'quickjs-ic-bench/arm64-cache-loads-20261109';(r/'bin').mkdir(parents=True,exist_ok=True);names=(prior/'producer-names.txt').read_text().splitlines();checks=[]
for name in ['base','loads','all']:
 v=r/name;v.mkdir(exist_ok=True);entry=(root/'quickjs-asm-aarch64.S').read_text();calls=(root/'quickjs-asm-calls.S.inc').read_text();control=(root/'quickjs-asm-control.S.inc').read_text();cache=(prior/'all/tos.S.inc').read_text()
 if name!='all':
  for op in ['get_array_el','get_array_el2']:cache=cache.replace(f'.quad Lcache_{op}\n',f'.quad Lcache_spill_{op}\n')
 first='    .if OP_\\name == OP_get_field';assert cache.count(first)==1
 table=''
 for i,op in enumerate(names):
  table+=f'    {".if" if i==0 else ".elseif"} OP_\\name == OP_{op}\n    .quad Lcache_{"spill_" if name=="base" else "load_"}{op}\n'
 cache=cache.replace(first,table+'    .elseif OP_\\name == OP_get_field',1)
 for short,text in [('calls',calls),('control',control),('tos',cache)]:
  (v/(short+'.S.inc')).write_text(text);entry=entry.replace(f'#include "quickjs-asm-{short}.S.inc"',f'#include "{v}/{short}.S.inc"')
 (v/'entry.S').write_text(entry);obj=v/'quickjs-asm-aarch64.o';subprocess.run(['clang','-g','-I'+str(root),'-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE','-c',str(v/'entry.S'),'-o',str(obj)],check=True)
 lib=v/'libquickjs.a';shutil.copy2(prior/'all/libquickjs.a',lib);subprocess.run(['ar','rcs',str(lib),str(obj)],check=True)
 for source,output in [(str(root/'tools/octane-focus.c'),f'focus-{name}'),(str(prior/'property-focus.c'),f'property-focus-{name}'),(str(root/'tools/octane-bytecode.c'),f'octane-{name}')]:
  subprocess.run(['clang','-O2','-g',source,str(lib),'-lm','-lpthread','-ldl','-o',str(r/'bin'/output)],check=True)
 subprocess.run(['clang','-g','-rdynamic',str(root/'.obj-arm64/qjs.o'),str(root/'.obj-arm64/repl.o'),str(lib),'-lm','-lpthread','-ldl','-o',str(r/f'bin/qjs-{name}')],check=True)
 with (v/'validation.log').open('w') as f:
  for test in ['test_asm_js_calls','test_asm_raw','test_asm_refcount','test_asm_interrupt']:
   subprocess.run(['clang','-g',str(root/'.obj-arm64/tests'/(test+'.o')),str(obj),str(lib),'-lm','-lpthread','-ldl','-o',str(v/test)],check=True)
   p=subprocess.run([str(v/test)],capture_output=True,text=True,timeout=90);f.write(p.stdout+p.stderr);assert p.returncode==0,(name,test,p.stderr);checks.append([name,test,p.returncode,p.stdout])
 symbols=subprocess.check_output(['nm','-n',str(r/f'bin/octane-{name}')],text=True);(v/'symbols.txt').write_text(symbols)
 if name=='base':base_symbols=symbols
 else:assert symbols==base_symbols,'layout control does not match'
(r/'validation.json').write_text(json.dumps(checks,indent=2)+'\n');print('Cache producer fallthrough controls passed the directed suites',flush=True)
