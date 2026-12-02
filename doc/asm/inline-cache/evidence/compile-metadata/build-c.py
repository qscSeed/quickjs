from pathlib import Path
import subprocess,shutil
R=Path.cwd();O=R/'.obj-ic-metadata/c';B=R.parent/'quickjs-llvm-ic/.obj-ic-decoder/c'
f=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL']
subprocess.run(['clang',*f,'-c','quickjs.c','-o',str(O/'quickjs.o')],check=True);shutil.copy2(B/'libquickjs.a',O/'libquickjs.a');subprocess.run(['ar','r',str(O/'libquickjs.a'),str(O/'quickjs.o')],check=True)
for test in ('test_ic_feedback','test_ic_bytecode'):
 subprocess.run(['clang',*f,'tests/'+test+'.c',str(O/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(O/test)],check=True);subprocess.run([str(O/test)],check=True)
print('C METADATA SMOKE PASS',flush=True)
