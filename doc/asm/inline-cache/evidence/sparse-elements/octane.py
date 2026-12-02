from pathlib import Path
import hashlib,json,os,re,statistics,subprocess,time
R=Path.cwd();O=R/'.obj-sparse';D=O/'full-octane';D.mkdir(exist_ok=True);(D/'logs').mkdir(exist_ok=True)
OLD=R.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode';NEW=Path('/Users/wangyimin/workspace/meituan/quickjs-llvm-ic-metadata/.obj-ic-metadata/plain/bytecode')
names=[m+'-'+p for m in ['plain','tos'] for p in ['baseline','parent','current']]
bins={v:(R.parent/'quickjs-llvm-ic/.obj-ic-vector'/v.split('-')[0]/'octane-baseline' if v.endswith('-baseline') else (Path('/Users/wangyimin/workspace/meituan/quickjs-llvm-ic-keyed-bridge/.obj-keyed-bridge') if v.endswith('-parent') else O)/v.split('-')[0]/'octane') for v in names}
inputs={v:NEW if not v.endswith('-baseline') else OLD for v in names}
expected={'Richards','DeltaBlue','Crypto','RayTrace','EarleyBoyer','RegExp','Splay','SplayLatency','NavierStokes','PdfJS','Mandreel','MandreelLatency','Gameboy','CodeLoad','Box2D','zlib','Typescript','Score (version 9)'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def state():
 data={k:subprocess.check_output(['pmset','-g',k],text=True) for k in ['batt','therm']}
 lines=subprocess.check_output(['ps','-Ao','pid,ppid,pcpu,comm'],text=True).splitlines()
 data['cpu_processes']=[s for s in lines[1:] if float(s.split(maxsplit=3)[2])>=5]
 return data
watch_rows=[]
def guarded_run(command):
 p=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,'TZ':'UTC'})
 while True:
  try:
   stdout,stderr=p.communicate(timeout=3)
   return subprocess.CompletedProcess(command,p.returncode,stdout,stderr)
  except subprocess.TimeoutExpired:
   table=subprocess.check_output(['ps','-Ao','pid,ppid,pcpu,comm'],text=True)
   rows=[line.split(maxsplit=3) for line in table.splitlines()[1:]]
   rg=[r for r in rows if len(r)==4 and '/Visual Studio Code.app/' in r[3] and r[3].endswith('/rg')]
   watch_rows.append(dict(time=time.strftime('%Y-%m-%dT%H:%M:%S%z'),rg_count=len(rg),rg_cpu=sum(float(r[2]) for r in rg)))
   (D/'interference-watch.json').write_text(json.dumps(watch_rows,indent=2)+'\n')
   if len(rg)>16:
    import signal
    owned={p.pid}
    while True:
     new=owned|{int(r[0]) for r in rows if int(r[1]) in owned}
     if new==owned:break
     owned=new
    for pid in sorted(owned,reverse=True):
     try:os.kill(pid,signal.SIGTERM)
     except ProcessLookupError:pass
    stdout,stderr=p.communicate()
    (D/'interference-abort.log').write_text(stdout+stderr)
    raise RuntimeError('External VS Code ripgrep concurrency; cohort not accepted; all prior samples preserved')
meta=dict(started=time.strftime('%Y-%m-%dT%H:%M:%S%z'),rounds=3,pgo=False,lto=False,reference=dict(baseline='accepted 68a1166',parent='d4e4fe6',current='d4e4fe6 plus checked sparse numeric own-descriptor IR'),binaries={v:dict(path=str(b),sha256=sha(b)) for v,b in bins.items()},bytecode_manifest=json.loads((Path('/Users/wangyimin/workspace/meituan/quickjs-llvm-ic-metadata/.obj-ic-metadata/bytecode-manifest.json')).read_text()),state_start=state())
(D/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n');rows=[]
assert "'AC Power'" in meta['state_start']['batt'],meta['state_start']
meta['environment_requirement']='caffeinate -d -i -s; uninterrupted AC power; no sleep/wake events; no overlapping builds/tests/profiles'
for v,b in bins.items():
 print('WARMUP',v,flush=True);p=subprocess.run([str(b),'--run',str(inputs[v]),'--suite','Richards'],capture_output=True,text=True,timeout=120,check=True);(D/'logs'/('warmup-'+v+'.log')).write_text(p.stdout+p.stderr)
orders=[names,list(reversed(names)),names[3:]+names[:3]]
for rnd,order in enumerate(orders,1):
 for v in order:
  assert sha(bins[v])==meta['binaries'][v]['sha256'];print('BEGIN OCTANE',rnd,v,flush=True);start=time.monotonic()
  before=state()
  assert "'AC Power'" in before['batt'],before
  wall_started=time.strftime('%Y-%m-%dT%H:%M:%S%z')
  command=['/usr/bin/time','-l',str(bins[v]),'--run',str(inputs[v])]
  p=guarded_run(command)
  log=p.stdout+p.stderr;(D/'logs'/f'{rnd}-{v}.log').write_text(log)
  scores={m[1]:float(m[2]) for m in re.finditer(r'^(.+): ([0-9]+(?:\.[0-9]+)?)\s*$',p.stdout,re.M)}
  valid=p.returncode==0 and set(scores)==expected and 'bytecode_files_loaded=21 source_files_loaded=0' in p.stderr
  usage={m[2]:int(m[1]) for m in re.finditer(r'^\s*(\d+)\s+(maximum resident set size|involuntary context switches|voluntary context switches|instructions retired|cycles elapsed|page reclaims|page faults)\s*$',p.stderr,re.M)}
  after=state()
  row=dict(wall_started=wall_started,wall_finished=time.strftime('%Y-%m-%dT%H:%M:%S%z'),state_after=after,state_before=before,round=rnd,variant=v,command=command,returncode=p.returncode,valid=valid,elapsed_seconds=time.monotonic()-start,scores=scores,rusage=usage);rows.append(row)
  (D/'runs.json').write_text(json.dumps(rows,indent=2)+'\n');print('END OCTANE',rnd,v,'score',scores.get('Score (version 9)'),'seconds',round(row['elapsed_seconds'],2),'valid',valid,flush=True)
  assert valid,log
  assert "'AC Power'" in after['batt'],after
summary={};contrasts={};total='Score (version 9)';components=sorted(expected-{total});throughput=[x for x in components if not x.endswith('Latency')]
for v in names:
 runs=[r for r in rows if r['variant']==v];ss=[r['scores'][total] for r in runs]
 summary[v]=dict(scores=ss,geometric_mean=statistics.geometric_mean(ss),median=statistics.median(ss),cv_percent=100*statistics.stdev(ss)/statistics.mean(ss),median_elapsed_seconds=statistics.median(r['elapsed_seconds'] for r in runs),median_max_rss_bytes=statistics.median(r['rusage']['maximum resident set size'] for r in runs))
for mode in ['plain','tos']:
 contrasts[mode]={}
 for before,after in [('baseline','current'),('parent','current')]:
  a=[r for r in rows if r['variant']==mode+'-'+before];b=[r for r in rows if r['variant']==mode+'-'+after];c={}
  for label,keys in [('total',[total]),('throughput',throughput),*[(s,[s]) for s in components]]:
   ratios=[statistics.geometric_mean(n['scores'][s]/o['scores'][s] for s in keys) for o,n in zip(a,b)]
   c[label]=dict(change_percent=100*(statistics.geometric_mean(ratios)-1),paired_changes_percent=[100*(x-1) for x in ratios])
  contrasts[mode][before+'-to-'+after]=c
meta.update(finished=time.strftime('%Y-%m-%dT%H:%M:%S%z'),state_end=state())
for v in names:assert sha(bins[v])==meta['binaries'][v]['sha256']
(D/'results.json').write_text(json.dumps(dict(metadata=meta,samples=rows,summary=summary,contrasts=contrasts),indent=2)+'\n')
print('OCTANE COMPLETE',json.dumps(summary),json.dumps(contrasts),flush=True)
