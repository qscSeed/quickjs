from pathlib import Path
import subprocess,shutil,json,hashlib
R=Path.cwd();O=R/'.obj-ic-initial';F=R/'.obj-ic-vector'
def run(a):print('RUN',' '.join(map(str,a)),flush=True);subprocess.run(list(map(str,a)),check=True)
for mode in ['plain','tos']:
 out=O/mode;out.mkdir(exist_ok=True)
 flags=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']
 if mode=='tos':flags+=['-DCONFIG_ASM_TOS_CACHE']
 run(['clang',*flags,'-c','quickjs.c','-o',out/'quickjs.o'])
 shutil.copy2(F/mode/'libquickjs.a',out/'libquickjs.a');run(['ar','r',out/'libquickjs.a',out/'quickjs.o'])
 run(['clang','-rdynamic',F/'octane-bytecode.o',out/'libquickjs.a','-lm','-lpthread','-ldl','-o',out/'octane'])
 run(['clang','-rdynamic',R.parent/'quickjs-llvm-builtins/.obj-validation-20261201/run-test262.o',out/'libquickjs.a','-lm','-lpthread','-ldl','-o',out/'run-test262'])
 for test in ['test_ic_initial','test_ic_shapes','test_ic_bytecode','test_ic_feedback','test_ic_named','test_ic_prototypes','test_ic_megamorphic']:
  run(['clang',*flags,'tests/'+test+'.c',out/'libquickjs.a','-lm','-lpthread','-ldl','-o',out/test]);run([out/test])
 (out/'bytecode').mkdir(exist_ok=True);run([out/'octane','--compile',R.parent/'quickjs-ic-bench/octane',out/'bytecode'])
 for p in (F/mode/'bytecode').glob('*.qbc'):assert p.read_bytes()==(out/'bytecode'/p.name).read_bytes(),(mode,p.name)
 print('BYTECODE IDENTICAL',mode,flush=True)
