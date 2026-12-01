from pathlib import Path
import sys,subprocess,shutil
R=Path.cwd();root=R/'.obj-ic-own-kind'
for mode in sys.argv[1:] or ['plain','tos']:
 O=root/mode;O.mkdir(parents=True,exist_ok=True)
 flags=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL']
 if mode!='c':flags+=['-DCONFIG_ASM_AARCH64']
 if mode=='tos':flags+=['-DCONFIG_ASM_TOS_CACHE']
 def run(args):print('RUN',' '.join(map(str,args)),flush=True);subprocess.run(list(map(str,args)),check=True)
 base=R/'.obj-ic-prefix'/mode
 shutil.copy2(base/'libquickjs.a',O/'libquickjs.a')
 if True:
  run(['clang',*flags,'-c','quickjs.c','-o',O/'quickjs.o']);run(['ar','r',O/'libquickjs.a',O/'quickjs.o'])
 if mode!='c':
  run(['python3','tools/asmgen/generate.py','--check','--output-dir',O/'gen',*(['--tos'] if mode=='tos' else [])])
  run(['clang',*flags,'-I'+str(O/'gen'),'-c','quickjs-asm-aarch64.S','-o',O/'quickjs-asm-aarch64.o'])
  run(['ar','r',O/'libquickjs.a',O/'gen/handlers.o',O/'quickjs-asm-aarch64.o'])
 for exe,obj,extra in [('qjs',R/'.obj-ic-keyed'/mode/'qjs.o',[R/'.obj-ic-vector/plain/repl.o']),('octane',R/'.obj-ic-vector/octane-bytecode.o',[]),('run-test262',R.parent/'quickjs-llvm-builtins/.obj-validation-20261201/run-test262.o',[])]:
  run(['clang','-rdynamic',obj,*extra,O/'libquickjs.a','-lm','-lpthread','-ldl','-o',O/exe])
 run(['clang',*flags,'tests/test_ic_own_class.c',O/'libquickjs.a','-lm','-lpthread','-ldl','-o',O/'test_ic_own_class']);run([O/'test_ic_own_class'])
