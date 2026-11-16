"""Repeat complete Octane with the exact previously frozen binaries."""
import hashlib,json,os,signal,subprocess,time
from pathlib import Path
root=Path.cwd();out=root/'.obj-octane-whole-pgo-20261116/retest'
variants=json.loads((out/'timed-binaries.json').read_text())
for name,v in variants.items():
    assert hashlib.sha256(Path(v['path']).read_bytes()).hexdigest()==v['sha256'],name
base=['python3','tools/bench-asm-codegen.py','OUT','--bytecode-dir',
      str(root.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode'),'--rounds','4','--order','alternate']
for name,v in variants.items():base += ['--plain' if name.startswith('plain') else '--cached',name+'='+v['path']]
record={'monitor':'wall-minus-monotonic bias at 1 Hz; >1s invalidates whole cohort; caffeinate -i; serial, no build/correctness jobs',
        'stages':[]}
for attempt in range(1,4):
    destination=out/('benchmark' if attempt==1 else 'benchmark-retry'+str(attempt))
    command=[str(destination) if x=='OUT' else x for x in base]
    status={'attempt':attempt,'output':str(destination),'command':command,
            'started':time.strftime('%Y-%m-%dT%H:%M:%S%z'),'running':True}
    record['stages'].append(status)
    (out/'timing-status.json').write_text(json.dumps(record,indent=2)+'\n')
    print('START',attempt,flush=True)
    wall=time.time();monotonic=time.monotonic();bias=wall-monotonic;jump=None
    with (out/(destination.name+'.log')).open('w') as log:
        process=subprocess.Popen(command,cwd=root,env={**os.environ,'TZ':'UTC'},stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
        while process.poll() is None:
            time.sleep(1)
            delta=time.time()-time.monotonic()-bias
            if abs(delta)>1:
                jump=delta;os.killpg(process.pid,signal.SIGINT)
                try:process.wait(timeout=10)
                except subprocess.TimeoutExpired:os.killpg(process.pid,signal.SIGKILL);process.wait()
                break
    status.update(running=False,returncode=process.returncode,wall_seconds=time.time()-wall,
                  monotonic_seconds=time.monotonic()-monotonic,clock_jump_seconds=jump,
                  finished=time.strftime('%Y-%m-%dT%H:%M:%S%z'))
    status['valid_clock']=jump is None and abs(status['wall_seconds']-status['monotonic_seconds'])<1
    (out/'timing-status.json').write_text(json.dumps(record,indent=2)+'\n')
    if not status['valid_clock']:
        (destination/'INVALID.json').write_text(json.dumps(status,indent=2)+'\n')
        print('INVALID_CLOCK',attempt,flush=True)
        if attempt==3:raise RuntimeError('three interrupted cohorts; retained evidence')
        continue
    if process.returncode:raise RuntimeError('benchmark failed; inspect log')
    break
record['complete']=True
(out/'timing-status.json').write_text(json.dumps(record,indent=2)+'\n')
print('ALL_COMPLETE',flush=True)
