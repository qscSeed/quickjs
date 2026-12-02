"""Build a separate counted image, then restore production sources exactly."""
from pathlib import Path
import hashlib,json,shutil,subprocess
R=Path.cwd();V=R.parent/'quickjs-llvm-ic-validity';O=R/'.obj-capacity';D=R/'.obj-cell-diag';D.mkdir(exist_ok=True)
assert 'MEGA CAPACITY CORRECTNESS PASS' in (O/'queued-validation.log').read_text()
patch=(V/'.obj-cell-diag/final-source.patch').read_bytes();(O/'diagnostic-source.patch').write_bytes(patch)
for name in ['build.py','calibrate.c','collect.py','analyze.py','cell-diag.h','cell-diag.inc','status-run.py']:
    shutil.copy2(V/'.obj-cell-diag'/name,D/name)
p=D/'build.py';s=p.read_text().replace("S=R.parent/'quickjs-llvm-ic-sparse/.obj-sparse'","S=R/'.obj-capacity'");p.write_text(s)
p=D/'collect.py';s=p.read_text().replace("R.parent/'quickjs-llvm-ic-sparse/.obj-sparse/tos/libquickjs.a'","R/'.obj-capacity/tos/libquickjs.a'");p.write_text(s)
p=D/'status-run.py';p.write_text(p.read_text().replace('perf/ic-validity-cost','perf/ic-mega-capacity diagnostic'))
paths=[R/name for name in ('quickjs.c','quickjs-ic.h','quickjs-ic-runtime.inc')]
original={p:p.read_bytes() for p in paths}
try:
    subprocess.run(['git','apply','--check','-'],input=patch,check=True)
    subprocess.run(['git','apply','-'],input=patch,check=True)
    (O/'diagnostic-source-hashes.json').write_text(json.dumps({str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},indent=2)+'\n')
    subprocess.run(['python3',str(D/'build.py')],check=True)
finally:
    for p,content in original.items():p.write_bytes(content)
    assert all(p.read_bytes()==content for p,content in original.items())
print('CAPACITY DIAGNOSTIC FROZEN; PRODUCTION SOURCES RESTORED EXACTLY',flush=True)
