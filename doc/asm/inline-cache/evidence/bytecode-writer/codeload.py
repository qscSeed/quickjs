from pathlib import Path
import subprocess,json,hashlib,time,re,statistics,os
R=Path.cwd();O=R/'.obj-ic-writer';F=R/'.obj-ic-vector';D=O/'codeload';D.mkdir(exist_ok=True)
OLD=R.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode';NEW=F/'plain/bytecode'
names=[m+'-'+p for m in ['plain','tos'] for p in ['mega','alloc','writer']]
bins={n: (F/n.split('-')[0]/'octane-mega' if n.endswith('-mega') else
          R/'.obj-ic-vector-alloc'/n.split('-')[0]/'octane' if n.endswith('-alloc') else
          O/n.split('-')[0]/'octane') for n in names}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
meta=dict(started=time.strftime('%Y-%m-%dT%H:%M:%S%z'),scope='isolated CodeLoad; not full Octane',rounds=3,pgo=False,lto=False,binaries={n:dict(path=str(p),sha256=sha(p)) for n,p in bins.items()},power_start=subprocess.check_output(['pmset','-g','batt'],text=True),thermal_start=subprocess.check_output(['pmset','-g','therm'],text=True))
rows=[]
for n,b in bins.items():
 p=subprocess.run([str(b),'--run',str(OLD if n.endswith('-mega') else NEW),'--suite','Richards'],capture_output=True,text=True,check=True);(D/('warmup-'+n+'.log')).write_text(p.stdout+p.stderr)
for rnd,order in enumerate([names,list(reversed(names)),names[3:]+names[:3]],1):
 for n in order:
  assert sha(bins[n])==meta['binaries'][n]['sha256'];cmd=['/usr/bin/time','-l',str(bins[n]),'--run',str(OLD if n.endswith('-mega') else NEW),'--suite','CodeLoad']
  t=time.monotonic();p=subprocess.run(cmd,capture_output=True,text=True,check=True,timeout=120,env={**os.environ,'TZ':'UTC'});(D/f'{rnd}-{n}.log').write_text(p.stdout+p.stderr)
  scores={m[1]:float(m[2]) for m in re.finditer(r'^(.+): ([0-9]+(?:\.[0-9]+)?)\s*$',p.stdout,re.M)}
  assert set(scores)=={'CodeLoad','Score (version 9)'} and 'bytecode_files_loaded=21 source_files_loaded=0' in p.stderr
  rows.append(dict(round=rnd,variant=n,command=cmd,seconds=time.monotonic()-t,scores=scores,returncode=p.returncode));(D/'runs.json').write_text(json.dumps(rows,indent=2)+'\n');print(rnd,n,scores['CodeLoad'],flush=True)
summary={n:dict(scores=[r['scores']['CodeLoad'] for r in rows if r['variant']==n],geometric_mean=statistics.geometric_mean(r['scores']['CodeLoad'] for r in rows if r['variant']==n)) for n in names}
contrasts={m:{a+'-to-'+b:100*(summary[m+'-'+b]['geometric_mean']/summary[m+'-'+a]['geometric_mean']-1) for a,b in [('mega','alloc'),('alloc','writer'),('mega','writer')]} for m in ['plain','tos']}
for n in names:assert sha(bins[n])==meta['binaries'][n]['sha256']
meta.update(finished=time.strftime('%Y-%m-%dT%H:%M:%S%z'),power_end=subprocess.check_output(['pmset','-g','batt'],text=True),thermal_end=subprocess.check_output(['pmset','-g','therm'],text=True))
(D/'results.json').write_text(json.dumps(dict(metadata=meta,samples=rows,summary=summary,contrasts=contrasts),indent=2)+'\n');print('COMPLETE',summary,contrasts,flush=True)
