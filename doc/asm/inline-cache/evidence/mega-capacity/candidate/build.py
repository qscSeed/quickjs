from pathlib import Path
import subprocess,shutil,json,hashlib
subprocess.run(['python3','tools/asmgen/generate.py','--layout-only'],check=True)
R=Path.cwd();O=R/'.obj-capacity';S=R.parent/'quickjs-llvm-ic-sparse/.obj-sparse';K=R.parent/'quickjs-llvm-ic-keyed-bridge/.obj-keyed-bridge';P=R.parent/'quickjs-llvm-ic';V=R.parent/'quickjs-llvm-builtins/.obj-validation-20261201';rows=[]
for mode in ['plain','tos','c']:
 D=O/mode;D.mkdir(exist_ok=True)
 def run(c):print('RUN',*map(str,c),flush=True);subprocess.run(list(map(str,c)),check=True)
 flags=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL']+(['-DCONFIG_ASM_AARCH64'] if mode!='c' else [])+(['-DCONFIG_ASM_TOS_CACHE'] if mode=='tos' else [])
 shutil.copy2((S if mode!='c' else K)/mode/'libquickjs.a',D/'libquickjs.a')
 if mode!='c':
  run(['python3','tools/asmgen/generate.py','--check','--output-dir',D/'gen',*(['--tos'] if mode=='tos' else [])])
  run(['clang',*flags,'-I'+str(D/'gen'),'-c','quickjs-asm-aarch64.S','-o',D/'quickjs-asm-aarch64.o'])
  run(['ar','r',D/'libquickjs.a',D/'quickjs-asm-aarch64.o',D/'gen/handlers.o'])
 run(['clang',*flags,'-c','quickjs.c','-o',D/'quickjs.o']);run(['ar','r',D/'libquickjs.a',D/'quickjs.o'])
 tests=['test_ic_feedback','test_ic_decode','test_ic_metadata','test_ic_keyed','test_ic_prototypes','test_ic_megamorphic','test_ic_transitions','test_asm_refcount','test_asm_raw'] if mode!='c' else ['test_ic_feedback','test_ic_metadata','test_ic_transitions']
 for t in tests:
  run(['clang',*flags,'tests/'+t+'.c',D/'libquickjs.a','-lm','-lpthread','-ldl','-o',D/t]);run([D/t])
 if mode!='c':
  run(['clang',P/'.obj-ic-vector/octane-bytecode.o',D/'libquickjs.a','-lm','-lpthread','-ldl','-o',D/'octane'])
  run(['clang','-rdynamic',V/'run-test262.o',D/'libquickjs.a','-lm','-lpthread','-ldl','-o',D/'run-test262'])
 rows.append(dict(mode=mode,library_sha256=hashlib.sha256((D/'libquickjs.a').read_bytes()).hexdigest()));print(mode,'MEGA CAPACITY DIRECTED PASS',flush=True)
(O/'build.json').write_text(json.dumps(rows,indent=2)+'\n')
