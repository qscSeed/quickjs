import hashlib,json,statistics,subprocess,time
from pathlib import Path
root=Path('.obj-gc-move-20261114');out=root/'confirm';out.mkdir();records=[];warmups=[]
binaries={}
for mode in ('plain','tos'):
 binaries[mode+'-actual']=Path('.obj-mainline-port-20261114/gc')/(mode+'-1')
 for variant in ('before','candidate'):binaries[mode+'-'+variant]=root/(mode+'-'+variant+'-measure')
hashes={k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in binaries.items()};wall=time.time();mono=time.monotonic()
for topology in ('all-roots','one-root'):
 labels=[k for k in binaries if topology=='all-roots' or not k.endswith('-actual')]
 # Identical predeclared warmup for every participating variant, separately
 # retained. Warmup never changes the graph or GC policy of measured processes.
 for label in labels:
  cmd=[str(binaries[label]),'2000000','public',topology]
  r=subprocess.run(cmd,capture_output=True,text=True,timeout=120,check=True);row=json.loads(r.stdout);row.update(variant=label,topology=topology);warmups.append(row)
 (out/'warmups.json').write_text(json.dumps(warmups,indent=2)+'\n')
 for diagnostic,rounds in [(False,12)]:
  for n in range(1,rounds+1):
   order=labels if n%2 else list(reversed(labels))
   for label in order:
    binary=binaries[label];assert hashlib.sha256(binary.read_bytes()).hexdigest()==hashes[label]
    cmd=[str(binary),'2000000','phases' if diagnostic else 'public',topology]
    start=time.monotonic();result=subprocess.run(cmd,capture_output=True,text=True,timeout=120,check=True);row=json.loads(result.stdout)
    row.update(round=n,variant=label,topology=topology,command=cmd,process_elapsed_seconds=time.monotonic()-start);records.append(row)
    (out/'runs.json').write_text(json.dumps(records,indent=2)+'\n')
    assert abs((time.time()-wall)-(time.monotonic()-mono))<1,'Clock discontinuity: entire GC cohort invalid'
   print('GC',topology,diagnostic,n,flush=True)
for topology in ('all-roots','one-root'):
 rows=[r for r in records if r['topology']==topology]
 assert len({(r['nodes'],r['objects_before'],r['objects_after'],r['heap_before'],r['threshold_before']) for r in rows})==1
summary={}
for topology in ('all-roots','one-root'):
 summary[topology]={}
 for diagnostic in (False,True):
  key=str(diagnostic);summary[topology][key]={}
  for label in binaries:
   rows=[r for r in records if r['variant']==label and bool(r['diagnostic'])==diagnostic and r['topology']==topology]
   if not rows:continue
   values=[r['cpu_ms'] for r in rows];d={'cpu_ms':statistics.median(values),'values':values,'cv_percent':statistics.stdev(values)/statistics.mean(values)*100}
   if diagnostic:d['phase_cpu_ms']=[statistics.median(r['phase_cpu_ms'][i] for r in rows) for i in range(4)]
   summary[topology][key][label]=d
(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
(out/'timing-proof.json').write_text(json.dumps({'binaries_sha256':hashes,'clock_valid':True,'valid_samples':len(records),'warmup_samples':len(warmups),'parameter_changes':False,'heap_states_identical_per_topology':True,'wall_seconds':time.time()-wall,'monotonic_seconds':time.monotonic()-mono},indent=2)+'\n')
print('ALL_COMPLETE',flush=True)
