from pathlib import Path
import subprocess
R=Path.cwd();O=R/'.obj-ic-initial'
for mode in ['plain','tos','c']:
 out=O/mode;out.mkdir(exist_ok=True)
 flags=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL']
 if mode!='c':flags+=['-DCONFIG_ASM_AARCH64']
 if mode=='tos':flags+=['-DCONFIG_ASM_TOS_CACHE']
 binary=out/'test_ic_initial'
 subprocess.run(['clang',*flags,'tests/test_ic_initial.c',str(O/'plain/libquickjs.a' if mode=='c' else out/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(binary)],check=True)
 subprocess.run([str(binary)],check=True)
 if mode=='c':
  subprocess.run(['clang',*flags,'-c','quickjs.c','-o',str(out/'quickjs.o')],check=True)
  subprocess.run(['clang','-rdynamic',str(R.parent/'quickjs-llvm-builtins/.obj-validation-20261201/run-test262.o'),str(out/'quickjs.o'),str(O/'plain/libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(out/'run-test262')],check=True)
