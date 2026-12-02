from pathlib import Path
import subprocess
R=Path.cwd();O=R/'.obj-active-guard'
for mode in ['plain','tos','c']:
 D=O/mode;flags=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL']+(['-DCONFIG_ASM_AARCH64'] if mode!='c' else [])+(['-DCONFIG_ASM_TOS_CACHE'] if mode=='tos' else [])
 subprocess.run(['clang',*flags,'-c','quickjs.c','-o',str(D/'quickjs.o')],check=True);subprocess.run(['ar','r',str(D/'libquickjs.a'),str(D/'quickjs.o')],check=True)
 for name in ['test_ic_feedback','test_ic_transitions',*(['test_ic_decode','test_ic_prototypes','test_ic_keyed'] if mode!='c' else [])]:
  exe=D/name;subprocess.run(['clang',*flags,'tests/'+name+'.c',str(D/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(exe)],check=True);subprocess.run([str(exe)],check=True)
 if mode!='c':
  subprocess.run(['clang',str(R.parent/'quickjs-llvm-ic/.obj-ic-vector/octane-bytecode.o'),str(D/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(D/'octane')],check=True)
  subprocess.run(['clang','-rdynamic',str(R.parent/'quickjs-llvm-builtins/.obj-validation-20261201/run-test262.o'),str(D/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(D/'run-test262')],check=True)
with (O/'compiler-final.log').open('w') as f:subprocess.run(['python3','-m','unittest','discover','-s','tools/asmgen','-p','test_*.py'],stdout=f,stderr=subprocess.STDOUT,check=True)
subprocess.run(['python3',str(O/'validate-rest.py')],check=True)
print('FINAL ACTIVE-GUARD CORRECTNESS PASS',flush=True)
