"""Wait for the observed benchmark batch, then attempt guarded preliminary work."""
from pathlib import Path
import datetime,json,subprocess,time
O=Path('.obj-active-guard');pid=71569
records=[]
while True:
    result=subprocess.run(['ps','-p',str(pid),'-o','command='],capture_output=True,text=True)
    if result.returncode or 'tools/bench-codecache.py' not in result.stdout:break
    records.append(dict(time=datetime.datetime.now().astimezone().isoformat(),pid=pid,command=result.stdout.strip()))
    (O/'wait-codecache.json').write_text(json.dumps(records,indent=2)+'\n')
    time.sleep(5)
commands=[('build',['python3',str(O/'post-validate-build.py')]),
          ('performance',['python3',str(O/'quiet-run.py'),'--','python3',str(O/'phase.py')])]
for state,command in commands:
    with (O/('queued-'+state+'.log')).open('w') as log:
        result=subprocess.run(['python3',str(O/'status-run.py'),state,'--',*command],stdout=log,stderr=subprocess.STDOUT)
    if result.returncode:raise SystemExit(result.returncode)
print('FINAL BUILD AND QUIET FIXED-WORK PHASE COMPLETE',flush=True)
