from pathlib import Path
import subprocess,json,re,hashlib,statistics,time,os
R=Path.cwd();O=R/'.obj-ic-autoinit';D=O/'isolated';D.mkdir(exist_ok=True);rows=[]
bins={v:(R/'.obj-ic-prefix' if v=='parent' else O)/'plain/octane' for v in ['parent','current']}
for rnd in range(1,4):
 for suite in ['Box2D','CodeLoad']:
  for v in (['parent','current'] if rnd!=2 else ['current','parent']):
   print('BEGIN',rnd,suite,v,flush=True);command=['/usr/bin/time','-l',str(bins[v]),'--run',str(R/'.obj-ic-vector/plain/bytecode'),'--suite',suite]
   start=time.monotonic();run=subprocess.run(command,capture_output=True,text=True,timeout=180)
   log=run.stdout+run.stderr;(D/f'{rnd}-{v}-{suite}.log').write_text(log)
   matches=re.findall(r'^'+suite+r': ([0-9]+(?:\.[0-9]+)?)$',run.stdout,re.M)
   assert run.returncode==0 and len(matches)==1 and 'bytecode_files_loaded=21 source_files_loaded=0' in run.stderr,log
   rows.append(dict(scope='Isolated ordinary-only diagnostic scoring; original full-suite samples are unchanged',round=rnd,suite=suite,variant=v,score=float(matches[0]),seconds=time.monotonic()-start,command=command,binary_sha256=hashlib.sha256(bins[v].read_bytes()).hexdigest()))
   (D/'runs.json').write_text(json.dumps(rows,indent=2)+'\n');print('END',rnd,suite,v,rows[-1]['score'],flush=True)
summary={s:dict(parent=[r['score'] for r in rows if r['suite']==s and r['variant']=='parent'],current=[r['score'] for r in rows if r['suite']==s and r['variant']=='current']) for s in ['Box2D','CodeLoad']}
for s,d in summary.items():d['change_percent']=100*(statistics.geometric_mean(d['current'])/statistics.geometric_mean(d['parent'])-1)
(D/'results.json').write_text(json.dumps(dict(summary=summary,samples=rows),indent=2)+'\n');print(summary,flush=True)
