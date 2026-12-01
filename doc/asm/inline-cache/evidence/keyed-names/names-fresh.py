from pathlib import Path
import subprocess,json,time,statistics,hashlib,sys
R=Path.cwd();D=R/'.obj-ic-normalize/names-fresh';D.mkdir(exist_ok=True);variants={}
for mode in ['plain','tos']:
 for label,p in [('original',R/'.obj-ic-keyed'/mode/'qjs-before'),('keyed',R/'.obj-ic-keyed'/mode/'qjs'),('width',R/'.obj-ic-normalize/width'/mode/'qjs'),('names',R/'.obj-ic-normalize/names'/mode/'qjs')]:variants[mode+'-'+label]=p
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
state=lambda:{k:subprocess.check_output(['pmset','-g',k],text=True) for k in ['batt','therm']}
meta=dict(rounds=3,pgo=False,lto=False,workload_sha256=sha(R/'.obj-ic-normalize/fresh.js'),started=time.strftime('%Y-%m-%dT%H:%M:%S%z'),state_start=state(),binaries={k:dict(path=str(p),sha256=sha(p)) for k,p in variants.items()});rows=[]
for rnd in range(3):
 names=list(variants);names=names[rnd:]+names[:rnd]
 for name in names:
  assert sha(variants[name])==meta['binaries'][name]['sha256']
  command=['/usr/bin/time','-l',str(variants[name]),'--std',str(R/'.obj-ic-normalize/fresh.js')];start=time.monotonic()
  p=subprocess.run(command,capture_output=True,text=True,check=True,timeout=120)
  (D/f'{rnd+1}-{name}.log').write_text(p.stdout+p.stderr)
  values=[json.loads(s) for s in p.stdout.splitlines()];assert len(values)==9
  rows.append(dict(round=rnd+1,variant=name,values=values,command=command,seconds=time.monotonic()-start,rusage=p.stderr));(D/'runs.json').write_text(json.dumps(rows,indent=2)+'\n');print(rnd+1,name,{v['name']:round(v['ms'],2) for v in values},flush=True)
summary={};contrasts={}
for name in variants:summary[name]={k:statistics.geometric_mean(v['ms'] for r in rows if r['variant']==name for v in r['values'] if v['name']==k) for k in [v['name'] for v in rows[0]['values']]}
for mode in ['plain','tos']:
 contrasts[mode]={}
 for before,after in [('width','names'),('keyed','names'),('original','names')]:
  contrasts[mode][before+'-to-'+after]={k:100*(summary[mode+'-'+after][k]/summary[mode+'-'+before][k]-1) for k in summary[mode+'-'+before]}
meta.update(finished=time.strftime('%Y-%m-%dT%H:%M:%S%z'),state_end=state());(D/'results.json').write_text(json.dumps(dict(metadata=meta,samples=rows,summary=summary,contrasts=contrasts),indent=2)+'\n');print('COMPLETE',json.dumps(contrasts),flush=True)
