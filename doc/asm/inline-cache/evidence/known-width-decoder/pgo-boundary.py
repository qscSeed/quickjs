from pathlib import Path
import subprocess
O=Path('.obj-ic-decoder')
for mode in ('plain','tos'):
 lib=O/'profile'/mode/'libquickjs-use.a';assert lib.exists(),lib
 flags=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']
 if mode=='tos':flags+=['-DCONFIG_ASM_TOS_CACHE']
 binary=O/mode/'test_ic_decode_pgo'
 subprocess.run(['clang',*flags,'tests/test_ic_decode.c',str(lib),'-lm','-lpthread','-ldl','-o',str(binary)],check=True)
 subprocess.run([str(binary)],check=True)
print('BOTH PROFILE-USE BOUNDARY FIXTURES PASS',flush=True)
