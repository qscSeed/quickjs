from pathlib import Path
import subprocess,json,hashlib
R=Path.cwd();O=R/'.obj-ic-vector';B=R.parent/'quickjs-ic-bench/arm64-bytecode-20261108';SRC=R.parent/'quickjs-ic-bench/octane'
def run(args):subprocess.run(list(map(str,args)),check=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old=json.loads((B/'manifest.json').read_text())
for file,rec in old.items():assert sha(SRC/file[:-4])==rec['source_sha256'],file
run(['clang','-O2','-g','-Wall','-Wextra','-Wno-unused-parameter','-I.','-c','tools/octane-bytecode.c','-o',O/'octane-bytecode.o'])
for mode in ['plain','tos']:
 out=O/mode
 for name,lib in [('baseline',R.parent/'quickjs-llvm-builtins/.obj-validation-fixed'/mode/'libquickjs.a'),('mega',R/'.obj-ic-mega-v2'/mode/'libquickjs.a'),('current',out/'libquickjs.a')]:
  run(['clang','-rdynamic',O/'octane-bytecode.o',lib,'-lm','-lpthread','-ldl','-o',out/('octane-'+name)])
 (out/'bytecode').mkdir(exist_ok=True)
 run([out/'octane-current','--compile',SRC,out/'bytecode'])
for file in old:
 assert (O/'plain/bytecode'/file).read_bytes()==(O/'tos/bytecode'/file).read_bytes(),file
meta={file:dict(old_sha256=sha(B/'bytecode'/file),new_sha256=sha(O/'plain/bytecode'/file),source_sha256=sha(SRC/file[:-4]),old_bytes=(B/'bytecode'/file).stat().st_size,new_bytes=(O/'plain/bytecode'/file).stat().st_size) for file in old}
(O/'bytecode-manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
run(['clang','-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','tools/ic-bytecode-inventory.c',O/'plain/libquickjs.a','-lm','-lpthread','-ldl','-o',O/'inventory'])
p=subprocess.run([str(O/'inventory'),*map(str,sorted((O/'plain/bytecode').glob('*.qbc')))],capture_output=True,text=True,check=True)
(O/'inventory.json').write_text(p.stdout)
print(p.stdout,flush=True)
