from pathlib import Path
import subprocess,json,hashlib
R=Path.cwd();O=R/'.obj-ic-hot-primary'
files=[*sorted((R/'tools/asmgen').glob('*.py')),*sorted(R.glob('quickjs*.inc')),*sorted(R.glob('quickjs*.h')),R/'quickjs.c']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before={str(p.relative_to(R)):sha(p) for p in files};(O/'source-before.json').write_text(json.dumps(before,indent=2)+'\n')
for name in ('micro-warm-measure','isolated'):
 with (O/(name+'-run.log')).open('w') as log:subprocess.run(['python3',str(O/(name+'.py'))],check=True,stdout=log,stderr=subprocess.STDOUT)
 print('PASS',name,flush=True)
assert {str(p.relative_to(R)):sha(p) for p in files}==before
print('PRELIMINARY PASS',flush=True)
