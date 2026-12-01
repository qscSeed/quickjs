from pathlib import Path
import subprocess,shutil,json,hashlib
R=Path.cwd();O=R/'.obj-ic-keyed';F=R/'.obj-ic-vector'
def run(a):print('RUN',' '.join(map(str,a)),flush=True);subprocess.run(list(map(str,a)),check=True)
for mode in ['plain','tos','c']:
 out=O/mode;out.mkdir(exist_ok=True)
 flags=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL']
 if mode!='c':flags+=['-DCONFIG_ASM_AARCH64']
 if mode=='tos':flags+=['-DCONFIG_ASM_TOS_CACHE']
 run(['clang',*flags,'-c','quickjs.c','-o',out/'quickjs.o'])
 shutil.copy2(R/'.obj-ic-initial'/('plain' if mode=='c' else mode)/'libquickjs.a',out/'libquickjs.a')
 members=[out/'quickjs.o']
 if mode!='c':
  run(['python3','tools/asmgen/generate.py','--check','--output-dir',out/'gen',*(['--tos'] if mode=='tos' else [])])
  run(['clang',*flags,'-I'+str(out/'gen'),'-c','quickjs-asm-aarch64.S','-o',out/'quickjs-asm-aarch64.o'])
  members += [out/'quickjs-asm-aarch64.o',out/'gen/handlers.o']
 run(['ar','r',out/'libquickjs.a',*members])
 run(['clang','-rdynamic',F/'octane-bytecode.o',out/'libquickjs.a','-lm','-lpthread','-ldl','-o',out/'octane'])
 run(['clang','-rdynamic',R.parent/'quickjs-llvm-builtins/.obj-validation-20261201/run-test262.o',out/'libquickjs.a','-lm','-lpthread','-ldl','-o',out/'run-test262'])
 run(['clang',*flags,'-c','qjs.c','-o',out/'qjs.o'])
 run(['clang','-rdynamic',out/'qjs.o',F/'plain/repl.o',out/'libquickjs.a','-lm','-lpthread','-ldl','-o',out/'qjs'])
 tests=['test_ic_keyed'] if mode=='c' else ['test_ic_keyed','test_ic_initial','test_ic_shapes','test_ic_bytecode','test_ic_feedback','test_ic_named','test_ic_prototypes','test_ic_megamorphic','test_asm_getters','test_asm_refcount','test_asm_proto_lookup']
 for test in tests:
  run(['clang',*flags,'tests/'+test+'.c',out/'libquickjs.a','-lm','-lpthread','-ldl','-o',out/test]);run([out/test])
 if mode!='c':
  (out/'bytecode').mkdir(exist_ok=True);run([out/'octane','--compile',R.parent/'quickjs-ic-bench/octane',out/'bytecode'])
  for p in (F/mode/'bytecode').glob('*.qbc'):assert p.read_bytes()==(out/'bytecode'/p.name).read_bytes(),(mode,p.name)
  print('BYTECODE IDENTICAL',mode,flush=True)
