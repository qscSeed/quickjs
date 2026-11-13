import hashlib,json,statistics,subprocess,time
from pathlib import Path
out=Path('.obj-gc-metadata-20261114');records=[];binaries={}
for mode in ('plain','tos'):
 binaries[mode+'-actual']=Path('.obj-mainline-port-20261114/gc')/(mode+'-1')
 for variant in ('before','candidate'):binaries[mode+'-'+variant]=out/(mode+'-'+variant+'-measure')
hashes={k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in binaries.items()};wall=time.time();mono=time.monotonic()
for diagnostic,rounds in [(False,6),(True,3)]:
 for n in range(1,rounds+1):
  labels=list(binaries) if n%2 else list(reversed(binaries))
  for label in labels:
   binary=binaries[label];assert hashlib.sha256(binary.read_bytes()).hexdigest()==hashes[label]
   start=time.monotonic();cmd=[str(binary),'1000000',*(['phases'] if diagnostic else [])]
   result=subprocess.run(cmd,capture_output=True,text=True,timeout=120,check=True);row=json.loads(result.stdout)
   row.update(round=n,variant=label,command=cmd,process_elapsed_seconds=time.monotonic()-start);records.append(row)
   (out/'runs.json').write_text(json.dumps(records,indent=2)+'\n')
   assert abs((time.time()-wall)-(time.monotonic()-mono))<1,'Clock discontinuity: entire GC cohort invalid'
  print('GC',diagnostic,n,flush=True)
assert len({(r['nodes'],r['objects_before'],r['objects_after'],r['heap_before'],r['threshold_before']) for r in records})==1
summary={}
for diagnostic in (False,True):
 summary[str(diagnostic)]={}
 for label in binaries:
  rows=[r for r in records if r['variant']==label and bool(r['diagnostic'])==diagnostic];values=[r['cpu_ms'] for r in rows]
  d={'cpu_ms':statistics.median(values),'values':values,'cv_percent':statistics.stdev(values)/statistics.mean(values)*100}
  if diagnostic:d['phase_cpu_ms']=[statistics.median(r['phase_cpu_ms'][i] for r in rows) for i in range(4)]
  summary[str(diagnostic)][label]=d
(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
(out/'timing-proof.json').write_text(json.dumps({'binaries_sha256':hashes,'clock_valid':True,'valid_samples':len(records),'parameter_changes':False,'heap_states_identical':True,'wall_seconds':time.time()-wall,'monotonic_seconds':time.monotonic()-mono},indent=2)+'\n')
print('ALL_COMPLETE',flush=True)
