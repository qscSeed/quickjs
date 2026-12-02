from pathlib import Path
import subprocess,shutil,json,hashlib
R=Path.cwd();O=R/'.obj-probe-guard';S=R.parent/'quickjs-llvm-ic-sparse/.obj-sparse';P=R.parent/'quickjs-llvm-ic';V=R.parent/'quickjs-llvm-builtins/.obj-validation-20261201';rows=[]
for mode in ['plain','tos']:
 D=O/mode;D.mkdir(exist_ok=True)
 def run(c):print('RUN',*map(str,c),flush=True);subprocess.run(list(map(str,c)),check=True)
 run(['python3','tools/asmgen/generate.py','--check','--output-dir',D/'gen',*(['--tos'] if mode=='tos' else [])])
 shutil.copy2(S/mode/'libquickjs.a',D/'libquickjs.a');run(['ar','r',D/'libquickjs.a',D/'gen/handlers.o'])
 flags=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']+(['-DCONFIG_ASM_TOS_CACHE'] if mode=='tos' else [])
 for t in ['test_ic_decode','test_ic_keyed','test_ic_prototypes','test_ic_transitions','test_asm_refcount','test_asm_raw']:
  run(['clang',*flags,'tests/'+t+'.c',D/'libquickjs.a','-lm','-lpthread','-ldl','-o',D/t]);run([D/t])
 run(['clang',P/'.obj-ic-vector/octane-bytecode.o',D/'libquickjs.a','-lm','-lpthread','-ldl','-o',D/'octane'])
 run(['clang','-rdynamic',V/'run-test262.o',D/'libquickjs.a','-lm','-lpthread','-ldl','-o',D/'run-test262'])
 rows.append(dict(mode=mode,library_sha256=hashlib.sha256((D/'libquickjs.a').read_bytes()).hexdigest(),binary_sha256=hashlib.sha256((D/'octane').read_bytes()).hexdigest()));print(mode,'SHARED ELEMENT COMPLETION AND DIRECTED PASS',flush=True)
(O/'build.json').write_text(json.dumps(rows,indent=2)+'\n')
