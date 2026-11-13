import hashlib,json,statistics,subprocess,time
from pathlib import Path
root=Path.cwd();out=root/'.obj-mainline-port-20261114';records=[];start=time.time();mono=time.monotonic();binaries={f'{m}-{v}':out/'gc'/f'{m}-{v}' for m in ['plain','tos'] for v in [0,1]};hashes={k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in binaries.items()}
for diagnostic in [False,True]:
 for round in range(1,6):
  labels=list(binaries) if round%2 else list(reversed(binaries))
  for label in labels:
   p=binaries[label];assert hashlib.sha256(p.read_bytes()).hexdigest()==hashes[label]
   r=subprocess.run([str(p),'100000',*(['phases'] if diagnostic else [])],capture_output=True,text=True,check=True,timeout=90)
   d=json.loads(r.stdout);d.update(round=round,variant=label);records.append(d)
   assert abs((time.time()-start)-(time.monotonic()-mono))<1,'clock discontinuity: invalidate whole cohort'
   (out/'gc-runs.json').write_text(json.dumps(records,indent=2)+'\n')
  print('GC',diagnostic,round,flush=True)
# Fixed heap topology, object and byte counts must match every control/candidate.
assert len({(x['nodes'],x['objects_before'],x['objects_after'],x['heap_before'],x['threshold_before']) for x in records})==1
summary={}
for diag in [False,True]:
 summary[str(diag)]={}
 for mode in ['plain','tos']:
  pair={v:[x for x in records if x['variant']==f'{mode}-{v}' and bool(x['diagnostic'])==diag] for v in [0,1]}
  b=statistics.median(x['cpu_ms'] for x in pair[0]);a=statistics.median(x['cpu_ms'] for x in pair[1]);row={'off_cpu_ms':b,'on_cpu_ms':a,'change_percent':100*(a/b-1)}
  if diag:row['phase_cpu_off']=[statistics.median(x['phase_cpu_ms'][i] for x in pair[0]) for i in range(4)];row['phase_cpu_on']=[statistics.median(x['phase_cpu_ms'][i] for x in pair[1]) for i in range(4)]
  summary[str(diag)][mode]=row
(out/'gc-summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(summary,flush=True)
(out/'gc-timing-proof.json').write_text(json.dumps({'binaries':hashes,'nodes':100000,'rounds':5,'clock_valid':True,'threshold_modified':False},indent=2)+'\n')
for suite in ['RegExp','Splay','PdfJS']:
 cmd=['python3','tools/bench-asm-codegen.py',str(out/('focus-'+suite)),'--bytecode-dir','../quickjs-ic-bench/arm64-bytecode-20261108/bytecode','--plain','before_plain=.obj-entry-frame/parent-final/plain/runner','--plain','ported_plain='+str(out/'plain/runner'),'--cached','before_tos=.obj-entry-frame/parent-final/tos/runner','--cached','ported_tos='+str(out/'tos/runner'),'--suite',suite,'--rounds','3','--order','alternate']
 wall=time.time();clock=time.monotonic()
 with (out/('focus-'+suite+'.log')).open('w') as f:subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,check=True)
 assert abs((time.time()-wall)-(time.monotonic()-clock))<1,'clock discontinuity: invalidate focus cohort'
 print('FOCUS COMPLETE',suite,flush=True)
print('ALL_COMPLETE',flush=True)
