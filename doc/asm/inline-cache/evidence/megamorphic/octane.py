from pathlib import Path
import hashlib,json,os,re,statistics,subprocess,time
R=Path.cwd();O=R/'.obj-ic-mega-v2';D=O/'octane';D.mkdir(exist_ok=True);(D/'logs').mkdir(exist_ok=True)
BC=R.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode'
names=['plain-baseline','plain-current','tos-baseline','tos-current'];bins={v:O/v.split('-')[0]/('octane-'+v.split('-')[1]) for v in names}
expected={'Richards','DeltaBlue','Crypto','RayTrace','EarleyBoyer','RegExp','Splay','SplayLatency','NavierStokes','PdfJS','Mandreel','MandreelLatency','Gameboy','CodeLoad','Box2D','zlib','Typescript','Score (version 9)'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def state():return {k:subprocess.check_output(['pmset','-g',k],text=True) for k in ['batt','therm']}
meta=dict(started=time.strftime('%Y-%m-%dT%H:%M:%S%z'),rounds=3,pgo=False,lto=False,binaries={v:dict(path=str(b),sha256=sha(b)) for v,b in bins.items()},bytecode_sha256={p.name:sha(p) for p in sorted(BC.glob('*.qbc'))},state_start=state())
assert len(meta['bytecode_sha256'])==21
(D/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n');rows=[]
# Original suite performs its own warmup; this extra untimed run warms executable pages equally.
for v,b in bins.items():
 print('WARMUP',v,flush=True);p=subprocess.run([str(b),'--run',str(BC),'--suite','Richards'],capture_output=True,text=True,timeout=120,check=True);(D/'logs'/('warmup-'+v+'.log')).write_text(p.stdout+p.stderr)
orders=[names,list(reversed(names)),['tos-baseline','tos-current','plain-current','plain-baseline']]
for rnd,order in enumerate(orders,1):
 for v in order:
  assert sha(bins[v])==meta['binaries'][v]['sha256'];print('BEGIN OCTANE',rnd,v,flush=True);start=time.monotonic()
  command=['/usr/bin/time','-l',str(bins[v]),'--run',str(BC)]
  p=subprocess.run(command,capture_output=True,text=True,timeout=1200,env={**os.environ,'TZ':'UTC'})
  log=p.stdout+p.stderr;(D/'logs'/f'{rnd}-{v}.log').write_text(log)
  scores={m[1]:float(m[2]) for m in re.finditer(r'^(.+): ([0-9]+(?:\.[0-9]+)?)\s*$',p.stdout,re.M)}
  valid=p.returncode==0 and set(scores)==expected and 'bytecode_files_loaded=21 source_files_loaded=0' in p.stderr
  usage={m[2]:int(m[1]) for m in re.finditer(r'^\s*(\d+)\s+(maximum resident set size|involuntary context switches|voluntary context switches|instructions retired|cycles elapsed|page reclaims|page faults)\s*$',p.stderr,re.M)}
  row=dict(round=rnd,variant=v,command=command,returncode=p.returncode,valid=valid,elapsed_seconds=time.monotonic()-start,scores=scores,rusage=usage);rows.append(row)
  (D/'runs.json').write_text(json.dumps(rows,indent=2)+'\n');print('END OCTANE',rnd,v,'score',scores.get('Score (version 9)'),'seconds',round(row['elapsed_seconds'],2),'valid',valid,flush=True)
  assert valid,log
summary={};contrasts={};total='Score (version 9)';components=sorted(expected-{total});throughput=[x for x in components if not x.endswith('Latency')]
for v in names:
 runs=[r for r in rows if r['variant']==v];ss=[r['scores'][total] for r in runs]
 summary[v]=dict(scores=ss,geometric_mean=statistics.geometric_mean(ss),median=statistics.median(ss),cv_percent=100*statistics.stdev(ss)/statistics.mean(ss),median_elapsed_seconds=statistics.median(r['elapsed_seconds'] for r in runs),median_max_rss_bytes=statistics.median(r['rusage']['maximum resident set size'] for r in runs))
for mode in ['plain','tos']:
 a=[r for r in rows if r['variant']==mode+'-baseline'];b=[r for r in rows if r['variant']==mode+'-current'];c={}
 for label,keys in [('total',[total]),('throughput',throughput),*[(s,[s]) for s in components]]:
  ratios=[statistics.geometric_mean(n['scores'][s]/o['scores'][s] for s in keys) for o,n in zip(a,b)]
  c[label]=dict(change_percent=100*(statistics.geometric_mean(ratios)-1),paired_changes_percent=[100*(x-1) for x in ratios])
 contrasts[mode]=c
meta.update(finished=time.strftime('%Y-%m-%dT%H:%M:%S%z'),state_end=state())
for v in names:assert sha(bins[v])==meta['binaries'][v]['sha256']
(D/'results.json').write_text(json.dumps(dict(metadata=meta,samples=rows,summary=summary,contrasts=contrasts),indent=2)+'\n')
print('OCTANE COMPLETE',json.dumps(summary),json.dumps(contrasts),flush=True)
