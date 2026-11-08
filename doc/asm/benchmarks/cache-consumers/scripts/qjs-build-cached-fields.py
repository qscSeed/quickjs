from pathlib import Path
import subprocess,shutil,re,json
root=Path('/Users/wangyimin/workspace/meituan/quickjs');r=root.parent/'quickjs-ic-bench/arm64-cached-fields-20261109';prior=r.parent/'arm64-cache-abi-20261109';loops=r.parent/'arm64-call-loops-20261109';checks=[]
for name in ['off','field','array','all']:
 v=r/name;v.mkdir(exist_ok=True)
 entry=(root/'quickjs-asm-aarch64.S').read_text();calls=(root/'quickjs-asm-calls.S.inc').read_text();control=(root/'quickjs-asm-control.S.inc').read_text();cache=(root/'quickjs-asm-tos.S.inc').read_text()
 where='/* One slot per byte value.';assert cache.count(where)==1;cache=cache.replace(where,(r/'cached-fields.inc').read_text()+(r/'cached-arrays.inc').read_text()+where,1)
 first='    .if OP_\\name == OP_add';assert cache.count(first)==1
 table=''
 for i,op in enumerate(['get_field','get_field2','get_length','get_array_el','get_array_el2']):
  enabled=name=='all' or name=='field' and i<3 or name=='array' and i>=3
  table+=f'    {".if" if i==0 else ".elseif"} OP_\\name == OP_{op}\n    .quad Lcache_{"spill_" if not enabled else ""}{op}\n'
 cache=cache.replace(first,table+'    .elseif OP_\\name == OP_add',1)
 for short,text in [('calls',calls),('control',control),('tos',cache)]:
  (v/(short+'.S.inc')).write_text(text);entry=entry.replace(f'#include "quickjs-asm-{short}.S.inc"',f'#include "{v}/{short}.S.inc"')
 (v/'entry.S').write_text(entry);obj=v/'quickjs-asm-aarch64.o';subprocess.run(['clang','-g','-I'+str(root),'-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE','-c',str(v/'entry.S'),'-o',str(obj)],check=True)
 lib=v/'libquickjs.a';shutil.copy2(prior/'old/libquickjs.a',lib);subprocess.run(['ar','rcs',str(lib),str(obj)],check=True)
 for source,output in [(str(root/'tools/octane-focus.c'),f'focus-{name}'),('/tmp/qjs-native-focus.c',f'native-focus-{name}'),(str(root/'tools/octane-bytecode.c'),f'octane-{name}')]:
  subprocess.run(['clang','-O2','-g',source,str(lib),'-lm','-lpthread','-ldl','-o',str(r/'bin'/output)],check=True)
 subprocess.run(['clang','-g','-rdynamic',str(root/'.obj-arm64/qjs.o'),str(root/'.obj-arm64/repl.o'),str(lib),'-lm','-lpthread','-ldl','-o',str(r/f'bin/qjs-{name}')],check=True)
 with (v/'validation.log').open('w') as f:
  for test in ['test_asm_js_calls','test_asm_raw','test_asm_refcount','test_asm_interrupt']:
   subprocess.run(['clang','-g',str(root/'.obj-arm64/tests'/(test+'.o')),str(obj),str(lib),'-lm','-lpthread','-ldl','-o',str(v/test)],check=True)
   p=subprocess.run([str(v/test)],capture_output=True,text=True,timeout=90);f.write(p.stdout+p.stderr);assert p.returncode==0,(name,test,p.stderr);checks.append([name,test,p.returncode,p.stdout])
 symbols=subprocess.check_output(['nm','-n',str(r/f'bin/octane-{name}')],text=True);(v/'symbols.txt').write_text(symbols)
 if name=='off':base_symbols=symbols
 else:assert symbols==base_symbols,'layout control does not match'
(r/'validation.json').write_text(json.dumps(checks,indent=2)+'\n');print('Cached field table-only controls passed the directed suites',flush=True)
