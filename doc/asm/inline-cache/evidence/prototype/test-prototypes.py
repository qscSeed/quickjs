from pathlib import Path
import subprocess
R=Path.cwd();O=R/'.obj-ic-proto-v2'
for mode in ['plain','tos']:
 flags=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']
 if mode=='tos':flags+=['-DCONFIG_ASM_TOS_CACHE']
 subprocess.run(['clang',*flags,'tests/test_ic_prototypes.c',str(O/mode/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(O/mode/'test_ic_prototypes')],check=True)
 subprocess.run([str(O/mode/'test_ic_prototypes')],check=True)
