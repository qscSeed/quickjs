from pathlib import Path
import subprocess,shutil
R=Path.cwd();O=R/'.obj-ic-primary-publication';C=O/'c';C.mkdir(exist_ok=True)
f=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL']
subprocess.run(['clang',*f,'-c','quickjs.c','-o',str(C/'quickjs.o')],check=True);shutil.copy2(R/'.obj-ic-decoder/c/libquickjs.a',C/'libquickjs.a');subprocess.run(['ar','r',str(C/'libquickjs.a'),str(C/'quickjs.o')],check=True)
for mode in ('plain','tos','c'):
 subprocess.run(['clang','-rdynamic',str(R.parent/'quickjs-llvm-builtins/.obj-validation-20261201/run-test262.o'),str(O/mode/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(O/mode/'run-test262')],check=True)
s=(R/'.obj-ic-decoder/validate.py').read_text().replace("out=root/'.obj-ic-decoder'","out=root/'.obj-ic-primary-publication'");(O/'validate.py').write_text(s)
subprocess.run(['python3',str(O/'validate.py')],check=True)
