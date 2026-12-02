from pathlib import Path
import subprocess
R=Path.cwd();O=R/'.obj-sparse';B=R.parent/'quickjs-llvm-ic-keyed-bridge/.obj-keyed-bridge'
for mode in ['plain','tos','c']:
 D=O/mode;D.mkdir(exist_ok=True);flags=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL']+(['-DCONFIG_ASM_AARCH64'] if mode!='c' else [])+(['-DCONFIG_ASM_TOS_CACHE'] if mode=='tos' else [])
 lib=D/'libquickjs.a' if mode!='c' else B/'c/libquickjs.a';subprocess.run(['clang',*flags,'tests/test_asm_sparse.c',str(lib),'-lm','-lpthread','-ldl','-o',str(D/'test_asm_sparse')],check=True);subprocess.run([str(D/'test_asm_sparse')],check=True);print(mode,'SPARSE CHECKS PASS',flush=True)
