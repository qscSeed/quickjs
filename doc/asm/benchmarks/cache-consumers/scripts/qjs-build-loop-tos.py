from pathlib import Path
import subprocess,shutil
root=Path('/Users/wangyimin/workspace/meituan/quickjs');r=root.parent/'quickjs-ic-bench/arm64-call-loops-20261109';c=r/'tos-core';c.mkdir(exist_ok=True)
flags=['-O2','-g','-funsigned-char','-fwrapv','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE']
subprocess.run(['clang',*flags,'-c','quickjs.c','-o',str(c/'quickjs.o')],cwd=root,check=True)
for name,source in [('tosbase','base'),('tosboth','both')]:
 v=r/name;v.mkdir(exist_ok=True);obj=v/'quickjs-asm-aarch64.o'
 subprocess.run(['clang','-g','-I'+str(root),'-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE','-c',str(r/source/'entry.S'),'-o',str(obj)],check=True)
 lib=v/'libquickjs.a';shutil.copy2(r/source/'libquickjs.a',lib);subprocess.run(['ar','rcs',str(lib),str(obj),str(c/'quickjs.o')],check=True)
 for sourcefile,output in [(str(root/'tools/octane-focus.c'),f'focus-{name}'),('/tmp/qjs-native-focus.c',f'native-focus-{name}'),(str(root/'tools/octane-bytecode.c'),f'octane-{name}')]:
  subprocess.run(['clang','-O2','-g',sourcefile,str(lib),'-lm','-lpthread','-ldl','-o',str(r/'bin'/output)],check=True)
 with (v/'validation.log').open('w') as f:
  for test in ['test_asm_js_calls','test_asm_raw','test_asm_refcount','test_asm_interrupt']:
   subprocess.run(['clang','-g',str(root/'.obj-arm64/tests'/(test+'.o')),str(obj),str(lib),'-lm','-lpthread','-ldl','-o',str(v/test)],check=True)
   p=subprocess.run([str(v/test)],capture_output=True,text=True,timeout=90);f.write(p.stdout+p.stderr);assert p.returncode==0,(name,test,p.stderr)
 print(name,'validated',flush=True)
