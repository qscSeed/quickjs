"""Freeze four validated binaries, then time serially with a clock gate."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import time

root=Path.cwd();out=root/'.obj-octane-whole-pgo-20261116/retry'
assert json.loads((out/'prepare-complete.json').read_text())['complete']
assert all(r['returncode']==0 for r in json.loads((out/'commands.json').read_text()))
source_proof=json.loads((out/'source-proof.json').read_text())
for name,expected in source_proof['source_sha256'].items():
    assert hashlib.sha256((root/name).read_bytes()).hexdigest()==expected,name
(out/'bins').mkdir()
variants={}
for mode in ('plain','tos'):
    proof=json.loads((out/mode/'proof.json').read_text())
    for phase,label in (('off','off'),('use','pgo')):
        source=out/mode/'bin'/(phase+'-runner')
        expected=proof['binaries'][phase+'-runner']
        assert hashlib.sha256(source.read_bytes()).hexdigest()==expected
        destination=out/'bins'/('v'+str(len(variants))+('-plain' if mode=='plain' else '-cache'))
        shutil.copy2(source,destination)
        variants[mode+'_'+label]={'source':str(source),'path':str(destination),'sha256':expected}
(out/'timed-binaries.json').write_text(json.dumps(variants,indent=2)+'\n')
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
