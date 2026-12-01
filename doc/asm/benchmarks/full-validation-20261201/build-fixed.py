import subprocess
from pathlib import Path
import shutil,subprocess,sys
ROOT=Path(subprocess.check_output(['git','rev-parse','--show-toplevel'],text=True).strip())
stage=sys.argv[1];mode=sys.argv[2];out=ROOT/('.obj-'+stage)/mode;out.mkdir(parents=True,exist_ok=True);gen=out/'gen'
def run(*args):subprocess.run(list(map(str,args)),cwd=ROOT,check=True)
flags=['-O2','-g','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']
if mode=='tos':flags+=['-DCONFIG_ASM_TOS_CACHE']
run('python3','tools/asmgen/generate.py','--check','--output-dir',gen,*(['--tos'] if mode=='tos' else []))
run('clang',*flags,'-c','quickjs.c','-o',out/'quickjs.o');run('clang',*flags,'-I'+str(gen),'-c','quickjs-asm-aarch64.S','-o',out/'quickjs-asm-aarch64.o')
shutil.copy2(ROOT/'.obj-builtin-v2'/mode/'libquickjs.a',out/'libquickjs.a');run('ar','r',out/'libquickjs.a',out/'quickjs.o',out/'quickjs-asm-aarch64.o',gen/'handlers.o')
base=ROOT.parent/'quickjs-llvm-baselines/.obj-octane-whole-pgo-20261116/retry'/mode/'off'
run('clang','-rdynamic',base/'qjs.o',base/'repl.o',out/'libquickjs.a','-lm','-lpthread','-ldl','-o',out/'qjs')
run('clang','-O2','-I.','tools/octane-bytecode.c',out/'libquickjs.a','-lm','-lpthread','-ldl','-o',out/'candidate')
for name in ['test_asm_getters','test_asm_cached_properties','test_asm_codegen','test_asm_builtin_calls','test_asm_frame_fallback','test_asm_apply_paths']:
 run(out/'qjs','--std','tests/'+name+'.js')
print('PASS',stage,mode,flush=True)
