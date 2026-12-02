from pathlib import Path
import subprocess,shutil,json,hashlib
R=Path.cwd();O=R/'.obj-keyed-bridge';B=R.parent/'quickjs-llvm-ic-metadata/.obj-ic-metadata';P=R.parent/'quickjs-llvm-ic';rows=[]
for mode in ['plain','tos','c']:
 D=O/mode;D.mkdir(exist_ok=True);f=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL']+(['-DCONFIG_ASM_AARCH64'] if mode!='c' else [])+(['-DCONFIG_ASM_TOS_CACHE'] if mode=='tos' else [])
 def run(c):print('RUN',*map(str,c),flush=True);subprocess.run(list(map(str,c)),check=True)
 run(['clang',*f,'-c','quickjs.c','-o',D/'quickjs.o']);shutil.copy2(B/mode/'libquickjs.a',D/'libquickjs.a');run(['ar','r',D/'libquickjs.a',D/'quickjs.o'])
 for t in ['test_ic_keyed','test_ic_transitions','test_asm_refcount']:
  if mode=='c' and t=='test_asm_refcount':continue
  run(['clang',*f,'tests/'+t+'.c',D/'libquickjs.a','-lm','-lpthread','-ldl','-o',D/t]);run([D/t])
 run(['clang',P/'.obj-ic-vector/octane-bytecode.o',D/'libquickjs.a','-lm','-lpthread','-ldl','-o',D/'octane'])
 rows.append(dict(mode=mode,library_sha256=hashlib.sha256((D/'libquickjs.a').read_bytes()).hexdigest(),binary_sha256=hashlib.sha256((D/'octane').read_bytes()).hexdigest()));print(mode,'BUILD AND TRANSITION CHECKS PASS',flush=True)
(O/'build.json').write_text(json.dumps(rows,indent=2)+'\n')
