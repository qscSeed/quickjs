from pathlib import Path
import subprocess,shutil,json,hashlib
R=Path.cwd();O=R/'.obj-sparse';P=R.parent/'quickjs-llvm-ic';B=R.parent/'quickjs-llvm-ic-keyed-bridge/.obj-keyed-bridge';rows=[]
for mode in ['plain','tos']:
 D=O/mode;D.mkdir(exist_ok=True)
 def run(c):print('RUN',*map(str,c),flush=True);subprocess.run(list(map(str,c)),check=True)
 run(['python3','tools/asmgen/generate.py','--check','--output-dir',D/'gen',*(['--tos'] if mode=='tos' else [])])
 shutil.copy2(B/mode/'libquickjs.a',D/'libquickjs.a');run(['ar','r',D/'libquickjs.a',D/'gen/handlers.o'])
 flags=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']+(['-DCONFIG_ASM_TOS_CACHE'] if mode=='tos' else [])
 for t in ['test_ic_keyed','test_asm_refcount','test_asm_raw']:
  run(['clang',*flags,'tests/'+t+'.c',D/'libquickjs.a','-lm','-lpthread','-ldl','-o',D/t]);run([D/t])
 run(['clang',P/'.obj-ic-vector/octane-bytecode.o',D/'libquickjs.a','-lm','-lpthread','-ldl','-o',D/'octane'])
 rows.append(dict(mode=mode,library_sha256=hashlib.sha256((D/'libquickjs.a').read_bytes()).hexdigest(),binary_sha256=hashlib.sha256((D/'octane').read_bytes()).hexdigest()));print(mode,'SPARSE BUILD AND DIRECTED PASS',flush=True)
(O/'build.json').write_text(json.dumps(rows,indent=2)+'\n')
