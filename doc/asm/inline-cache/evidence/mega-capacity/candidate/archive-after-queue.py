"""Follow the already-running queue without restarting or duplicating its jobs."""
from pathlib import Path
import datetime,json,subprocess,time
R=Path.cwd();O=R/'.obj-capacity';V=R.parent/'quickjs-llvm-ic-validity';pid=78485;rows=[]
while True:
    p=subprocess.run(['ps','-p',str(pid),'-o','command='],capture_output=True,text=True)
    if p.returncode or '.obj-capacity/after-codecache.py' not in p.stdout:break
    rows.append(dict(time=datetime.datetime.now().astimezone().isoformat(),pid=pid,command=p.stdout.strip()))
    (O/'wait-own-queue.json').write_text(json.dumps(rows,indent=2)+'\n');time.sleep(5)
if 'CAPACITY CORRECTNESS AND EVENT COMPARISON COMPLETE' not in (O/'after-codecache.log').read_text():
    raise SystemExit('Queue did not complete; retain source/data and inspect the actual failed/deferred step')
changed=subprocess.check_output(['git','-C',str(V),'diff','--name-only','--','quickjs.c','quickjs-ic.h','quickjs-ic-runtime.inc'],text=True)
if not changed and (V/'doc/asm/inline-cache/evidence/cell-lifetimes/provenance.json').exists():
    print('Parent study already archived and runtime restored',flush=True)
else:
    with (O/'queued-parent-archive.log').open('w') as log:
        p=subprocess.run(['python3',str(O/'status-run.py'),'build','--','python3',str(V/'.obj-cell-diag/archive.py')],stdout=log,stderr=subprocess.STDOUT)
    raise SystemExit(p.returncode)
