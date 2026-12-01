from pathlib import Path
import subprocess
R=Path.cwd();O=R/'.obj-ic-writer';C=O/'c';C.mkdir(exist_ok=True)
flags=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL']
def run(a):print('RUN',' '.join(map(str,a)),flush=True);subprocess.run(list(map(str,a)),check=True)
run(['clang',*flags,'-c','quickjs.c','-o',C/'quickjs.o'])
run(['clang','-rdynamic',R.parent/'quickjs-llvm-builtins/.obj-validation-20261201/run-test262.o',C/'quickjs.o',O/'plain/libquickjs.a','-lm','-lpthread','-ldl','-o',C/'run-test262'])
run(['clang',*flags,'tests/test_ic_bytecode.c',O/'plain/libquickjs.a','-lm','-lpthread','-ldl','-o',C/'test_ic_bytecode'])
run([C/'test_ic_bytecode'])
for name in ['validate','asan','compiler-phases','codeload']:
 print('BEGIN',name,flush=True);run(['python3','-u',O/(name+'.py')])
