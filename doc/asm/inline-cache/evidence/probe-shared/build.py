from pathlib import Path
import subprocess,shutil,sys,json,hashlib
R=Path.cwd();stage,mode=sys.argv[1:];O=R/'.obj-ic-probe'/stage/mode;O.mkdir(parents=True,exist_ok=True)
flags=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']
if mode=='tos':flags+=['-DCONFIG_ASM_TOS_CACHE']
def run(args):print('RUN',' '.join(map(str,args)),flush=True);subprocess.run(list(map(str,args)),check=True)
gen=O/'gen';run(['python3','tools/asmgen/generate.py','--check','--output-dir',gen,*(['--tos'] if mode=='tos' else [])])
run(['clang',*flags,'-I'+str(gen),'-c','quickjs-asm-aarch64.S','-o',O/'quickjs-asm-aarch64.o'])
shutil.copy2(R/'.obj-ic-initial'/mode/'libquickjs.a',O/'libquickjs.a');run(['ar','r',O/'libquickjs.a',O/'quickjs-asm-aarch64.o',gen/'handlers.o'])
run(['clang','-rdynamic',R/'.obj-ic-vector/octane-bytecode.o',O/'libquickjs.a','-lm','-lpthread','-ldl','-o',O/'octane'])
for test in ['test_ic_initial','test_ic_named','test_ic_prototypes','test_ic_megamorphic','test_asm_getters','test_asm_refcount']:
 run(['clang',*flags,'tests/'+test+'.c',O/'libquickjs.a','-lm','-lpthread','-ldl','-o',O/test]);run([O/test])
print('SMOKE PASS',stage,mode,flush=True)
