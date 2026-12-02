"""Freeze final hashes and relink uninstrumented phase counters after validation."""
from pathlib import Path
import hashlib,json,subprocess
R=Path.cwd();O=R/'.obj-active-guard'
assert 'FINAL ACTIVE-GUARD CORRECTNESS PASS' in (O/'final-validation-2.log').read_text()
rows=[]
for mode in ('plain','tos','c'):
    directory=O/mode
    row=dict(mode=mode,library_sha256=hashlib.sha256((directory/'libquickjs.a').read_bytes()).hexdigest())
    if mode!='c':
        row['octane_sha256']=hashlib.sha256((directory/'octane').read_bytes()).hexdigest()
        assert any(x['mode']==mode and x['exact_upstream_failures'] and
                   x['binary_sha256']==hashlib.sha256((directory/'run-test262').read_bytes()).hexdigest()
                   for x in json.loads((O/'test262-results.json').read_text()))
    rows.append(row)
(O/'build-final.json').write_text(json.dumps(rows,indent=2)+'\n')
subprocess.run(['python3',str(O/'prepare-phase.py')],check=True)
print('FINAL LIBRARIES AND PHASE IMAGES FROZEN',flush=True)
