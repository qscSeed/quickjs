import subprocess
from pathlib import Path
import hashlib,json,os,re,statistics,subprocess,time
ROOT=Path(subprocess.check_output(['git','rev-parse','--show-toplevel'],text=True).strip());OUT=ROOT/'.obj-validation-20261201';D=OUT/'octane';D.mkdir(exist_ok=True);(D/'logs').mkdir(exist_ok=True);BC=ROOT.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode'
expected={'Richards','DeltaBlue','Crypto','RayTrace','EarleyBoyer','RegExp','Splay','SplayLatency','NavierStokes','PdfJS','Mandreel','MandreelLatency','Gameboy','CodeLoad','Box2D','zlib','Typescript','Score (version 9)'}
bins={'upstream':OUT/'octane-upstream','plain-before':ROOT/'.obj-builtin-v2/plain/candidate','tos-before':ROOT/'.obj-builtin-v2/tos/candidate','plain-current':ROOT/'.obj-getter-v3/plain/candidate','tos-current':ROOT/'.obj-getter-v3/tos/candidate'}
hashes={k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in bins.items()}
metadata=dict(started=time.strftime('%Y-%m-%dT%H:%M:%S%z'),binaries={k:dict(path=str(p),sha256=hashes[k]) for k,p in bins.items()},bytecode_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in BC.glob('*.qbc')},power_start=subprocess.check_output(['pmset','-g','batt'],text=True),thermal_start=subprocess.check_output(['pmset','-g','therm'],text=True),rounds=3,pgo=False,lto=False)
(D/'metadata.json').write_text(json.dumps(metadata,indent=2)+'\n');rows=[]
for rnd in range(3):
 order=list(bins);order=order[rnd:]+order[:rnd]
 for v in order:
  assert hashes[v]==hashlib.sha256(bins[v].read_bytes()).hexdigest()
  print('BEGIN',rnd+1,v,flush=True);start=time.monotonic()
  r=subprocess.run([str(bins[v]),'--run',str(BC)],capture_output=True,text=True,timeout=1200,env={**os.environ,'TZ':'UTC'})
  log=r.stdout+r.stderr;(D/'logs'/f'{rnd+1}-{v}.log').write_text(log)
  scores={m[1]:float(m[2]) for m in re.finditer(r'^(.+): ([0-9]+(?:\.[0-9]+)?)\s*$',r.stdout,re.M)}
  valid=r.returncode==0 and set(scores)==expected and 'bytecode_files_loaded=21 source_files_loaded=0' in r.stderr
  rows.append(dict(round=rnd+1,variant=v,scores=scores,elapsed_seconds=time.monotonic()-start,returncode=r.returncode,valid=valid));(D/'runs.json').write_text(json.dumps(rows,indent=2)+'\n')
  print('END',rnd+1,v,valid,scores.get('Score (version 9)'),round(rows[-1]['elapsed_seconds'],1),flush=True);assert valid,log
summary={};contrasts={};total='Score (version 9)';components=sorted(expected-{total});throughput=[s for s in components if not s.endswith('Latency')]
for v in bins:
 vals=[r['scores'][total] for r in rows if r['variant']==v];summary[v]=dict(scores=vals,geometric_mean=statistics.geometric_mean(vals),median=statistics.median(vals),cv_percent=100*statistics.stdev(vals)/statistics.mean(vals))
for mode in ['plain','tos']:
 for v,ref in [(mode+'-current',mode+'-before'),(mode+'-current','upstream')]:
  a={z:[r for r in rows if r['variant']==z] for z in [v,ref]};c={}
  for label,keys in [('total',[total]),('throughput',throughput),*[(s,[s]) for s in components]]:
   ratios=[statistics.geometric_mean(n['scores'][s]/o['scores'][s] for s in keys) for o,n in zip(a[ref],a[v])]
   c[label]=dict(change_percent=100*(statistics.geometric_mean(ratios)-1),paired_changes_percent=[100*(r-1) for r in ratios])
  contrasts[v+'/'+ref]=c
metadata.update(finished=time.strftime('%Y-%m-%dT%H:%M:%S%z'),power_end=subprocess.check_output(['pmset','-g','batt'],text=True),thermal_end=subprocess.check_output(['pmset','-g','therm'],text=True))
assert hashes=={k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in bins.items()}
(D/'results.json').write_text(json.dumps(dict(metadata=metadata,samples=rows,summary=summary,contrasts=contrasts),indent=2)+'\n');print('OCTANE COMPLETE',json.dumps(summary),flush=True)
