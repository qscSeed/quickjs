import json,os,signal,subprocess,time
from pathlib import Path
os.environ['TZ']='UTC'
root=Path.cwd();out=root/'.obj-mainline-repair-20261114'
commands={'Crypto-final': ['python3', 'tools/bench-asm-codegen.py', 'OUT', '--bytecode-dir', '../quickjs-ic-bench/arm64-bytecode-20261108/bytecode', '--rounds', '6', '--order', 'alternate', '--suite', 'Crypto', '--cached', 'runtime=/Users/wangyimin/workspace/meituan/quickjs-llvm-baselines/.obj-mainline-port-20261114/tos/runner', '--cached', 'before_fix=/Users/wangyimin/workspace/meituan/quickjs-llvm-baselines/.obj-mainline-typed-20261114/final/tos/runner', '--cached', 'primitive_only=/Users/wangyimin/workspace/meituan/quickjs-llvm-baselines/.obj-mainline-repair-20261114/outlined/tos/runner', '--cached', 'extended=/Users/wangyimin/workspace/meituan/quickjs-llvm-baselines/.obj-mainline-repair-20261114/extended/tos/runner'], 'Box2D-final': ['python3', 'tools/bench-asm-codegen.py', 'OUT', '--bytecode-dir', '../quickjs-ic-bench/arm64-bytecode-20261108/bytecode', '--rounds', '6', '--order', 'alternate', '--suite', 'Box2D', '--plain', 'runtime=/Users/wangyimin/workspace/meituan/quickjs-llvm-baselines/.obj-mainline-port-20261114/plain/runner', '--plain', 'before_fix=/Users/wangyimin/workspace/meituan/quickjs-llvm-baselines/.obj-mainline-typed-20261114/final/plain/runner', '--plain', 'primitive_only=/Users/wangyimin/workspace/meituan/quickjs-llvm-baselines/.obj-mainline-repair-20261114/outlined/plain/runner', '--plain', 'extended=/Users/wangyimin/workspace/meituan/quickjs-llvm-baselines/.obj-mainline-repair-20261114/extended/plain/runner']}
record={'monitor':'wall-minus-monotonic bias sampled at 1 Hz; absolute jump >1s invalidates and stops entire cohort; caffeinate -i; no concurrent compiler/correctness jobs','stages':[]}
(out/'final-timing-status.json').write_text(json.dumps(record,indent=2)+'\n')
# Allow the preparation's compiler activity to finish before measuring.
time.sleep(3)
for phase,template in commands.items():
 for attempt in range(1,4):
  dest=out/(phase if attempt==1 else phase+'-retry'+str(attempt));cmd=[str(dest) if x=='OUT' else x for x in template]
  status={'phase':phase,'attempt':attempt,'output':str(dest),'command':cmd,'started':time.strftime('%Y-%m-%dT%H:%M:%S%z'),'running':True}
  record['stages'].append(status);(out/'final-timing-status.json').write_text(json.dumps(record,indent=2)+'\n')
  print('START',phase,attempt,flush=True)
  wall=time.time();start=time.monotonic();bias=wall-start;jump=None
  with (out/(dest.name+'.log')).open('w') as log:
   p=subprocess.Popen(cmd,cwd=root,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
   while p.poll() is None:
    time.sleep(1)
    delta=time.time()-time.monotonic()-bias
    if abs(delta)>1:
     jump=delta;os.killpg(p.pid,signal.SIGINT)
     try:p.wait(timeout=10)
     except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait()
     break
  status.update(running=False,returncode=p.returncode,wall_seconds=time.time()-wall,monotonic_seconds=time.monotonic()-start,clock_jump_seconds=jump,finished=time.strftime('%Y-%m-%dT%H:%M:%S%z'))
  status['valid_clock']=jump is None and abs(status['wall_seconds']-status['monotonic_seconds'])<1
  (out/'final-timing-status.json').write_text(json.dumps(record,indent=2)+'\n')
  if not status['valid_clock']:
   (dest/'INVALID.json').write_text(json.dumps({'reason':'Wall clock discontinuity / machine suspend; entire cohort invalid','stage':status},indent=2)+'\n')
   print('INVALID_CLOCK',phase,attempt,jump,flush=True)
   if attempt==3:raise RuntimeError('three interrupted cohorts; retain evidence')
   continue
  if p.returncode:raise RuntimeError(phase+' failed; inspect logs')
  print('DONE',phase,flush=True);break
record['complete']=True;(out/'final-timing-status.json').write_text(json.dumps(record,indent=2)+'\n')
print('ALL_COMPLETE',flush=True)
