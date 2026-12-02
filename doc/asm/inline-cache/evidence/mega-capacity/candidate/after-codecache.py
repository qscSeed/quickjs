"""Defer to the observed live benchmark batch, then attempt guarded work."""
from pathlib import Path
import datetime,json,subprocess,time
O=Path('.obj-capacity');pid=78170;observations=[]
while True:
    p=subprocess.run(['ps','-p',str(pid),'-o','command='],capture_output=True,text=True)
    if p.returncode or 'tools/bench-codecache.py' not in p.stdout:break
    observations.append(dict(time=datetime.datetime.now().astimezone().isoformat(),pid=pid,command=p.stdout.strip()))
    (O/'wait-codecache.json').write_text(json.dumps(observations,indent=2)+'\n');time.sleep(5)
for state,script,label in [('validation','validate-all.py','validation'),('build','build-diagnostic.py','diagnostic-build'),('validation','collect-diagnostic.py','diagnostic-collection')]:
    with (O/('queued-'+label+'.log')).open('w') as output:
        p=subprocess.run(['python3',str(O/'status-run.py'),state,'--','python3',str(O/script)],stdout=output,stderr=subprocess.STDOUT)
    if p.returncode:raise SystemExit(p.returncode)
with (O/'queued-parent-archive.log').open('w') as output:
    p=subprocess.run(['python3',str(O/'status-run.py'),'build','--','python3',str(Path.cwd().parent/'quickjs-llvm-ic-validity/.obj-cell-diag/archive.py')],stdout=output,stderr=subprocess.STDOUT)
if p.returncode:raise SystemExit(p.returncode)
print('CAPACITY CORRECTNESS AND EVENT COMPARISON COMPLETE',flush=True)
