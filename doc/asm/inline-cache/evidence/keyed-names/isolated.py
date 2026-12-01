from pathlib import Path
import subprocess,json,hashlib,time,re,statistics,os
R=Path.cwd();O=R/'.obj-ic-normalize/names';F=R/'.obj-ic-vector';D=O/'isolated';D.mkdir(exist_ok=True)
OLD=R.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode';NEW=F/'plain/bytecode'
names=[m+'-'+p for m in ['plain','tos'] for p in ['parent','current']]
bins={n:(R/'.obj-ic-keyed' if n.endswith('-parent') else O)/n.split('-')[0]/'octane' for n in names}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
meta=dict(started=time.strftime('%Y-%m-%dT%H:%M:%S%z'),scope='isolated Gameboy, Typescript and CodeLoad; parent 6f15f71 vs final normalization/name policy; not full Octane',rounds=3,pgo=False,lto=False,binaries={n:dict(path=str(p),sha256=sha(p)) for n,p in bins.items()},power_start=subprocess.check_output(['pmset','-g','batt'],text=True),thermal_start=subprocess.check_output(['pmset','-g','therm'],text=True))
rows=[]
for n,b in bins.items():
 p=subprocess.run([str(b),'--run',str(NEW),'--suite','Richards'],capture_output=True,text=True,check=True);(D/('warmup-'+n+'.log')).write_text(p.stdout+p.stderr)
for suite in ['Gameboy','Typescript','CodeLoad']:
 for rnd,order in enumerate([names,list(reversed(names)),names[2:]+names[:2]],1):
  for n in order:
   assert sha(bins[n])==meta['binaries'][n]['sha256'];cmd=['/usr/bin/time','-l',str(bins[n]),'--run',str(NEW),'--suite',suite]
   t=time.monotonic();p=subprocess.run(cmd,capture_output=True,text=True,check=True,timeout=120,env={**os.environ,'TZ':'UTC'});(D/f'{suite}-{rnd}-{n}.log').write_text(p.stdout+p.stderr)
   scores={m[1]:float(m[2]) for m in re.finditer(r'^(.+): ([0-9]+(?:\.[0-9]+)?)\s*$',p.stdout,re.M)}
   assert set(scores)=={suite,'Score (version 9)'} and 'bytecode_files_loaded=21 source_files_loaded=0' in p.stderr
   rows.append(dict(round=rnd,suite=suite,variant=n,command=cmd,seconds=time.monotonic()-t,scores=scores,returncode=p.returncode));(D/'runs.json').write_text(json.dumps(rows,indent=2)+'\n');print(suite,rnd,n,scores[suite],flush=True)
summary={suite:{n:dict(scores=[r['scores'][suite] for r in rows if r['variant']==n and r['suite']==suite],geometric_mean=statistics.geometric_mean(r['scores'][suite] for r in rows if r['variant']==n and r['suite']==suite)) for n in names} for suite in ['Gameboy','Typescript','CodeLoad']}
contrasts={suite:{m:100*(summary[suite][m+'-current']['geometric_mean']/summary[suite][m+'-parent']['geometric_mean']-1) for m in ['plain','tos']} for suite in summary}
for n in names:assert sha(bins[n])==meta['binaries'][n]['sha256']
meta.update(finished=time.strftime('%Y-%m-%dT%H:%M:%S%z'),power_end=subprocess.check_output(['pmset','-g','batt'],text=True),thermal_end=subprocess.check_output(['pmset','-g','therm'],text=True))
(D/'results.json').write_text(json.dumps(dict(metadata=meta,samples=rows,summary=summary,contrasts=contrasts),indent=2)+'\n');print('COMPLETE',summary,contrasts,flush=True)
