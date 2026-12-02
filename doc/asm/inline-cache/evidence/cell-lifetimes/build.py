from pathlib import Path
import hashlib,json,shutil,subprocess
R=Path.cwd();O=R/'.obj-cell-diag';P=R.parent/'quickjs-llvm-ic';S=R.parent/'quickjs-llvm-ic-sparse/.obj-sparse';rows=[]
def run(command):
    print('RUN',*map(str,command),flush=True);subprocess.run(list(map(str,command)),check=True)
flags=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE','-DCONFIG_IC_CELL_DIAGNOSTICS']
lib=O/'libquickjs.a';shutil.copy2(S/'tos/libquickjs.a',lib)
run(['clang',*flags,'-c','quickjs.c','-o',O/'quickjs.o']);run(['ar','r',lib,O/'quickjs.o'])
run(['clang',*flags,O/'calibrate.c',lib,'-lm','-lpthread','-ldl','-o',O/'calibrate'])
run(['clang',P/'.obj-ic-shape-work/fixed-driver.o',lib,'-lm','-lpthread','-ldl','-o',O/'fixed'])
for name in ['libquickjs.a','quickjs.o','calibrate','fixed']:
    p=O/name;rows.append(dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
(O/'images.json').write_text(json.dumps(rows,indent=2)+'\n')
print('CELL DIAGNOSTIC BUILD PASS; accepted native object/assembly retained; no timing image',flush=True)
