from pathlib import Path
import subprocess,shutil
R=Path.cwd();O=R/'.obj-ic-metadata';P=R.parent/'quickjs-llvm-ic'
for mode in ('plain','tos'):
 D=O/mode;D.mkdir(exist_ok=True);f=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']+(['-DCONFIG_ASM_TOS_CACHE'] if mode=='tos' else [])
 def run(a):subprocess.run(list(map(str,a)),check=True)
 run(['python3','tools/asmgen/generate.py','--check','--output-dir',D/'gen',*(['--tos'] if mode=='tos' else [])])
 run(['clang',*f,'-c','quickjs.c','-o',D/'quickjs.o'])
 run(['clang',*f,'-I'+str(D/'gen'),'-c','quickjs-asm-aarch64.S','-o',D/'quickjs-asm-aarch64.o'])
 shutil.copy2(P/'.obj-ic-primary-publication'/mode/'libquickjs.a',D/'libquickjs.a');run(['ar','r',D/'libquickjs.a',D/'quickjs.o',D/'quickjs-asm-aarch64.o',D/'gen/handlers.o'])
 for test in ('test_ic_metadata','test_ic_feedback','test_ic_bytecode'):
  run(['clang',*f,'tests/'+test+'.c',D/'libquickjs.a','-lm','-lpthread','-ldl','-o',D/test]);run([D/test])
 print(mode,'NATIVE METADATA SMOKE PASS',flush=True)
