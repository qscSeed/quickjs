from pathlib import Path
import subprocess,json,time,statistics,hashlib,re,os
R=Path.cwd();O=R/'.obj-ic-proto-v2';D=O/'gameboy';D.mkdir(exist_ok=True);BC=R.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode'
names=[mode+'-'+phase for mode in ['plain','tos'] for phase in ['baseline','named','current']]
bins={name:O/name.split('-')[0]/('octane-'+name.split('-')[1]) for name in names}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
meta=dict(scope='isolated Gameboy, not whole Octane',rounds=3,pgo=False,lto=False,started=time.strftime('%Y-%m-%dT%H:%M:%S%z'),binaries={n:dict(path=str(p),sha256=sha(p)) for n,p in bins.items()},bytecode_sha256={p.name:sha(p) for p in sorted(BC.glob('*.qbc'))},power_start=subprocess.check_output(['pmset','-g','batt'],text=True),thermal_start=subprocess.check_output(['pmset','-g','therm'],text=True))
(D/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
for n,b in bins.items():
 p=subprocess.run([str(b),'--run',str(BC),'--suite','Richards'],capture_output=True,text=True,check=True,timeout=120);(D/('warmup-'+n+'.log')).write_text(p.stdout+p.stderr)
rows=[];orders=[names,list(reversed(names)),['tos-named','tos-current','tos-baseline','plain-named','plain-current','plain-baseline']]
for rnd,order in enumerate(orders,1):
 for n in order:
  assert sha(bins[n])==meta['binaries'][n]['sha256'];print('BEGIN',rnd,n,flush=True);start=time.monotonic()
  command=['/usr/bin/time','-l',str(bins[n]),'--run',str(BC),'--suite','Gameboy']
  p=subprocess.run(command,capture_output=True,text=True,check=True,timeout=300,env={**os.environ,'TZ':'UTC'});(D/f'{rnd}-{n}.log').write_text(p.stdout+p.stderr)
  scores={m[1]:float(m[2]) for m in re.finditer(r'^(.+): ([0-9]+(?:\.[0-9]+)?)\s*$',p.stdout,re.M)}
  assert set(scores)=={'Gameboy','Score (version 9)'} and 'bytecode_files_loaded=21 source_files_loaded=0' in p.stderr
  row=dict(round=rnd,variant=n,command=command,seconds=time.monotonic()-start,returncode=p.returncode,scores=scores,rusage=p.stderr);rows.append(row)
  (D/'runs.json').write_text(json.dumps(rows,indent=2)+'\n');print('END',rnd,n,scores['Gameboy'],flush=True)
summary={};contrasts={}
for n in names:
 a=[r['scores']['Gameboy'] for r in rows if r['variant']==n];summary[n]=dict(scores=a,geometric_mean=statistics.geometric_mean(a),median=statistics.median(a),cv_percent=100*statistics.stdev(a)/statistics.mean(a))
for mode in ['plain','tos']:
 contrasts[mode]={}
 for phase in ['baseline','named']:
  a=[r['scores']['Gameboy'] for r in rows if r['variant']==mode+'-'+phase];b=[r['scores']['Gameboy'] for r in rows if r['variant']==mode+'-current'];ratios=[y/x for x,y in zip(a,b)]
  contrasts[mode][phase]=dict(change_percent=100*(statistics.geometric_mean(ratios)-1),paired_changes_percent=[100*(x-1) for x in ratios])
meta.update(finished=time.strftime('%Y-%m-%dT%H:%M:%S%z'),power_end=subprocess.check_output(['pmset','-g','batt'],text=True),thermal_end=subprocess.check_output(['pmset','-g','therm'],text=True))
for n in names:assert sha(bins[n])==meta['binaries'][n]['sha256']
(D/'results.json').write_text(json.dumps(dict(metadata=meta,samples=rows,summary=summary,contrasts=contrasts),indent=2)+'\n');print('COMPLETE',json.dumps(summary),json.dumps(contrasts),flush=True)
