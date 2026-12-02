from pathlib import Path
import hashlib,json,os,re,statistics,subprocess,time,datetime
R=Path.cwd();O=R/'.obj-ic-poly-probe';D=O/'isolated';(D/'logs').mkdir(parents=True,exist_ok=True)
variants=[m+'-'+v for m in ('plain','tos') for v in ('parent','candidate')]
bins={v:(R/'.obj-ic-decoder' if v.endswith('parent') else O)/v.split('-')[0]/'octane' for v in variants};bc=R/'.obj-ic-vector/plain/bytecode'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
files=['tools/asmgen/backend.py','tools/asmgen/ir.py','tools/asmgen/contract.json','quickjs-asm-layout.inc','quickjs-asm-layout.h'];sources={p:sha(R/p) for p in files}
def state():
 return dict(power=subprocess.check_output(['pmset','-g','batt'],text=True),thermal=subprocess.check_output(['pmset','-g','therm'],text=True),processes=subprocess.check_output(['ps','-Ao','pid,ppid,pcpu,command'],text=True))
start=datetime.datetime.now().astimezone();meta=dict(started=start.isoformat(),rounds=3,pgo=False,lto=False,scope='isolated standard non-PGO Octane suites, original 21 bytecodes and checks; not full-suite score',source=sources,binaries={v:dict(path=str(p),sha256=sha(p)) for v,p in bins.items()},state_start=state());assert "'AC Power'" in meta['state_start']['power'];(D/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n');rows=[]
for v in variants:
 p=subprocess.run([str(bins[v]),'--run',str(bc),'--suite','Richards'],capture_output=True,text=True,check=True,timeout=150);(D/'logs'/('warmup-'+v+'.log')).write_text(p.stdout+p.stderr)
for rnd,order in enumerate([variants,variants[::-1],variants[2:]+variants[:2]],1):
 for suite in ('Splay','Gameboy','Typescript'):
  for v in order:
   before=state();assert "'AC Power'" in before['power'];assert sha(bins[v])==meta['binaries'][v]['sha256']
   print('BEGIN',rnd,v,suite,flush=True);tick=time.monotonic();command=['/usr/bin/time','-l',str(bins[v]),'--run',str(bc),'--suite',suite]
   p=subprocess.run(command,capture_output=True,text=True,timeout=240);(D/'logs'/f'{rnd}-{v}-{suite}.log').write_text(p.stdout+p.stderr)
   scores={m[1]:float(m[2]) for m in re.finditer(r'^(.+): ([0-9]+(?:\.[0-9]+)?)\s*$',p.stdout,re.M)}
   assert p.returncode==0 and suite in scores and 'Score (version 9)' in scores and 'bytecode_files_loaded=21 source_files_loaded=0' in p.stderr,p.stdout+p.stderr
   after=state();assert "'AC Power'" in after['power']
   rows.append(dict(round=rnd,suite=suite,variant=v,command=command,scores=scores,seconds=time.monotonic()-tick,state_before=before,state_after=after));(D/'runs.json').write_text(json.dumps(rows,indent=2)+'\n');print('END',rnd,v,suite,scores,flush=True)
end=datetime.datetime.now().astimezone();events=[]
for line in subprocess.check_output(['pmset','-g','log'],text=True).splitlines():
 if re.search(r'\b(?:Sleep|DarkWake|Wake)\s{2,}',line):
  try:t=datetime.datetime.strptime(line[:25],'%Y-%m-%d %H:%M:%S %z')
  except ValueError:continue
  if start.replace(microsecond=0)<=t<=end:events.append(line)
meta.update(finished=end.isoformat(),sleep_wake_events=events,state_end=state());assert not events,events;assert sources=={p:sha(R/p) for p in files}
summary={}
for suite in ('Splay','Gameboy','Typescript'):
 summary[suite]={}
 for mode in ('plain','tos'):
  a=[r for r in rows if r['suite']==suite and r['variant']==mode+'-parent'];b=[r for r in rows if r['suite']==suite and r['variant']==mode+'-candidate'];keys=[suite]+(['SplayLatency'] if suite=='Splay' else []);summary[suite][mode]={}
  for k in keys:
   ratios=[y['scores'][k]/x['scores'][k] for x,y in zip(a,b)];summary[suite][mode][k]=dict(parent=[r['scores'][k] for r in a],candidate=[r['scores'][k] for r in b],change_percent=100*(statistics.geometric_mean(ratios)-1),paired_changes_percent=[100*(r-1) for r in ratios])
(D/'results.json').write_text(json.dumps(dict(metadata=meta,summary=summary,samples=rows),indent=2)+'\n');print('ISOLATED COMPLETE',json.dumps(summary),flush=True)
