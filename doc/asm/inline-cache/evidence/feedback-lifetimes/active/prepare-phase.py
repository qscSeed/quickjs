from pathlib import Path
import subprocess,hashlib,json
R=Path.cwd();O=R/'.obj-active-guard/phase';O.mkdir(exist_ok=True);P=R.parent/'quickjs-llvm-ic';S=R.parent/'quickjs-llvm-ic-sparse/.obj-sparse';K=R.parent/'quickjs-llvm-ic-keyed-bridge/.obj-keyed-bridge';manifest={}
subprocess.run(['clang','-O2','-c',str(K/'phase-counters.c'),'-o',str(O/'counters.o')],check=True)
for n,lib in [('parent',S/'tos/libquickjs.a'),('current',R/'.obj-active-guard/tos/libquickjs.a')]:
 subprocess.run(['clang',str(P/'.obj-ic-shape-work/fixed-driver.o'),str(O/'counters.o'),str(lib),'-lm','-lpthread','-ldl','-o',str(O/n)],check=True)
 manifest[n]=dict(path=str(O/n),sha256=hashlib.sha256((O/n).read_bytes()).hexdigest())
(O/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
