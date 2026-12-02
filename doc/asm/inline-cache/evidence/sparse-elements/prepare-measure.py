from pathlib import Path
import subprocess
R=Path.cwd();O=R/'.obj-sparse';K=R.parent/'quickjs-llvm-ic-keyed-bridge/.obj-keyed-bridge';T=R.parent/'quickjs-llvm-ic-transition/.obj-ic-noalloc'
s=(K/'phase.py').read_text().replace("O=R/'.obj-keyed-bridge/phase'","O=R/'.obj-sparse/phase'").replace("C=R/'.obj-keyed-bridge'","C=R/'.obj-sparse'")
s=s.replace("'parent':M/'tos/libquickjs.a'","'parent':R.parent/'quickjs-llvm-ic-keyed-bridge/.obj-keyed-bridge/tos/libquickjs.a'")
start=s.index("stub=R/");end=s.index('rows=[]')
prepare=s[start:end].replace("stub=R/'.obj-keyed-bridge/phase-counters.c'","stub=R.parent/'quickjs-llvm-ic-keyed-bridge/.obj-keyed-bridge/phase-counters.c'")
# Build phase executables before any hardware or scored run; preserve their full manifests.
exec(s[:start]+prepare+"(O/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\\n')",{})
measure=s[:start]+prepare[prepare.index("names="):prepare.index('for n in names:')]+"manifest=json.loads((O/'manifest.json').read_text())\n"+s[end:]
(O/'phase.py').write_text(measure)
s=(T/'octane.py').read_text().replace("O=R/'.obj-ic-noalloc'","O=R/'.obj-sparse'").replace("Path('/Users/wangyimin/workspace/meituan/quickjs-llvm-ic-metadata/.obj-ic-metadata') if v.endswith('-parent')","Path('/Users/wangyimin/workspace/meituan/quickjs-llvm-ic-keyed-bridge/.obj-keyed-bridge') if v.endswith('-parent')").replace("parent='af66ace',current='af66ace plus spare-capacity transition experiment'","parent='d4e4fe6',current='d4e4fe6 plus checked sparse numeric own-descriptor IR'")
(O/'octane.py').write_text(s)
s=(T/'measure-full.py').read_text().replace("O=R/'.obj-ic-noalloc'","O=R/'.obj-sparse'")
s=s.replace("subprocess.run(['python3',str(O/'octane.py')],check=True)","subprocess.run(['python3',str(O/'phase.py')],check=True)\nsubprocess.run(['python3',str(O/'octane.py')],check=True)")
(O/'measure-all.py').write_text(s)
