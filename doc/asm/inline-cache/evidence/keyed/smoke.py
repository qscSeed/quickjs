from pathlib import Path
import subprocess,shutil,sys
R=Path.cwd();mode=sys.argv[1] if len(sys.argv)>1 else 'plain';O=R/'.obj-ic-keyed'/mode;O.mkdir(exist_ok=True)
f=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL']
if mode!='c':f+=['-DCONFIG_ASM_AARCH64']
if mode=='tos':f+=['-DCONFIG_ASM_TOS_CACHE']
def run(a):print('RUN',' '.join(map(str,a)),flush=True);subprocess.run(list(map(str,a)),check=True)
if mode!='c':
 gen=O/'gen'
 run(['python3','tools/asmgen/generate.py','--check','--output-dir',gen,*(['--tos'] if mode=='tos' else [])])
 run(['clang',*f,'-I'+str(gen),'-c','quickjs-asm-aarch64.S','-o',O/'quickjs-asm-aarch64.o'])
 shutil.copy2(R/'.obj-ic-initial'/mode/'libquickjs.a',O/'libquickjs.a');run(['ar','r',O/'libquickjs.a',O/'quickjs-asm-aarch64.o',gen/'handlers.o'])
lib=O/'libquickjs.a' if mode!='c' else R/'.obj-ic-initial/plain/libquickjs.a'
run(['clang',*f,'tests/test_ic_keyed.c',lib,'-lm','-lpthread','-ldl','-o',O/'test_ic_keyed']);run([O/'test_ic_keyed'])
