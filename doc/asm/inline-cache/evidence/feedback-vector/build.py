from pathlib import Path
import subprocess,shutil
ROOT=Path.cwd(); OUT=ROOT/'.obj-ic-vector'; BASE=ROOT.parent/'quickjs-llvm-builtins/.obj-validation-fixed'
def run(args):
 print('RUN', ' '.join(map(str,args)),flush=True)
 subprocess.run(list(map(str,args)),check=True)
for mode in ['plain','tos']:
 out=OUT/mode;out.mkdir(exist_ok=True)
 flags=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']
 if mode=='tos':flags+=['-DCONFIG_ASM_TOS_CACHE']
 gen=out/'gen'
 run(['python3','tools/asmgen/generate.py','--check','--output-dir',gen,*(['--tos'] if mode=='tos' else [])])
 run(['clang',*flags,'-c','quickjs.c','-o',out/'quickjs.o'])
 run(['clang',*flags,'-I'+str(gen),'-c','quickjs-asm-aarch64.S','-o',out/'quickjs-asm-aarch64.o'])
 shutil.copy2(BASE/mode/'libquickjs.a',out/'libquickjs.a')
 run(['ar','r',out/'libquickjs.a',out/'quickjs.o',out/'quickjs-asm-aarch64.o',gen/'handlers.o'])
 cli=ROOT.parent/'quickjs-llvm-baselines/.obj-octane-whole-pgo-20261116/retry'/mode/'off'
 run(['clang','-rdynamic',cli/'qjsc.o',out/'libquickjs.a','-lm','-lpthread','-ldl','-o',out/'qjsc'])
 run([out/'qjsc','-s','-c','-o',out/'repl.c','-m','repl.js'])
 run(['clang',*flags,'-c',out/'repl.c','-o',out/'repl.o'])
 run(['clang','-rdynamic',cli/'qjs.o',out/'repl.o',out/'libquickjs.a','-lm','-lpthread','-ldl','-o',out/'qjs'])
 run(['clang',*flags,'tests/test_ic_feedback.c',out/'libquickjs.a','-lm','-lpthread','-ldl','-o',out/'test_ic_feedback'])
 run([out/'test_ic_feedback'])
 for test in ['test_ic_bytecode','test_ic_shapes','test_ic_named','test_ic_prototypes','test_ic_megamorphic','test_asm_getters','test_asm_proto_lookup','test_asm_refcount']:
  run(['clang',*flags,'tests/'+test+'.c',out/'libquickjs.a','-lm','-lpthread','-ldl','-o',out/test])
  run([out/test])
 for name in ['test_asm_getters','test_asm_object_rest','test_asm_codegen','test_asm_cached_properties','test_asm_builtin_calls','test_asm_frame_fallback','test_asm_apply_paths']:
  run([out/'qjs','--std','tests/'+name+'.js'])
 runner=ROOT.parent/'quickjs-llvm-builtins/.obj-validation-20261201/run-test262.o'
 run(['clang','-rdynamic',runner,out/'libquickjs.a','-lm','-lpthread','-ldl','-o',out/'run-test262'])
print('NAMED BUILDS AND SMOKE PASSED',flush=True)
