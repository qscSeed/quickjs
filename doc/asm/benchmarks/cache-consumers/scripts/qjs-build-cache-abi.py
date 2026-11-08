from pathlib import Path
import subprocess,shutil,json,re
root=Path('/Users/wangyimin/workspace/meituan/quickjs');r=root.parent/'quickjs-ic-bench/arm64-cache-abi-20261109';loops=r.parent/'arm64-call-loops-20261109';checks=[]
for name in ['old','padded','regs']:
 v=r/name;v.mkdir(exist_ok=True)
 entry=(root/'quickjs-asm-aarch64.S').read_text() if name=='regs' else (r/'old-source/quickjs-asm-aarch64.S').read_text()
 calls=(root/'quickjs-asm-calls.S.inc').read_text() if name=='regs' else (loops/'both/calls.S.inc').read_text()
 control=(root/'quickjs-asm-control.S.inc').read_text() if name=='regs' else (r/'old-source/quickjs-asm-control.S.inc').read_text()
 cache=(root/'quickjs-asm-tos.S.inc').read_text() if name=='regs' else (r/'old-source/quickjs-asm-tos.S.inc').read_text()
 if name=='padded':
  entry=entry.replace('#else\n#ifdef __APPLE__\n    adrp x24, Lcache_table','#else\n    nop\n#ifdef __APPLE__\n    adrp x24, Lcache_table',1)
  cache=cache.replace('Lcache_flush:\n    stp x0, x1, [x21, #-16]','Lcache_flush:\n    stp x0, x1, [x21, #-16]\n    nop',1)
 for filename,text in [('calls.S.inc',calls),('control.S.inc',control),('tos.S.inc',cache)]:
  (v/filename).write_text(text)
 for short in ['calls','control','tos']:entry=entry.replace(f'#include "quickjs-asm-{short}.S.inc"',f'#include "{v}/{short}.S.inc"')
 (v/'entry.S').write_text(entry);obj=v/'quickjs-asm-aarch64.o';subprocess.run(['clang','-g','-I'+str(root),'-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE','-c',str(v/'entry.S'),'-o',str(obj)],check=True)
 lib=v/'libquickjs.a';shutil.copy2(loops/'tosboth/libquickjs.a',lib);subprocess.run(['ar','rcs',str(lib),str(obj)],check=True)
 for source,output in [(str(root/'tools/octane-focus.c'),f'focus-{name}'),('/tmp/qjs-native-focus.c',f'native-focus-{name}'),(str(root/'tools/octane-bytecode.c'),f'octane-{name}')]:
  subprocess.run(['clang','-O2','-g',source,str(lib),'-lm','-lpthread','-ldl','-o',str(r/'bin'/output)],check=True)
 with (v/'validation.log').open('w') as f:
  for test in ['test_asm_js_calls','test_asm_raw','test_asm_refcount','test_asm_interrupt']:
   subprocess.run(['clang','-g',str(root/'.obj-arm64/tests'/(test+'.o')),str(obj),str(lib),'-lm','-lpthread','-ldl','-o',str(v/test)],check=True)
   p=subprocess.run([str(v/test)],capture_output=True,text=True,timeout=90);f.write(p.stdout+p.stderr);assert p.returncode==0,(name,test,p.stderr);checks.append([name,test,p.returncode,p.stdout])
 symbols=subprocess.check_output(['nm','-n',str(r/f'bin/octane-{name}')],text=True);(v/'symbols.txt').write_text(symbols)
 if name=='padded':padded_symbols=symbols
 if name=='regs':assert symbols==padded_symbols,'layout control does not match'
(r/'validation.json').write_text(json.dumps(checks,indent=2)+'\n')
print('Cache ABI controls and four directed suites passed; padded/regs have identical symbol addresses',flush=True)
