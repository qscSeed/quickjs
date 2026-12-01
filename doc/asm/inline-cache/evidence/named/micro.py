from pathlib import Path
import subprocess,json,time,statistics,hashlib
ROOT=Path.cwd();out=ROOT/'.obj-ic-named-v4';variants={};rows=[]
for mode in ['plain','tos']:
 variants[mode+'-before']=ROOT/'.obj-ic-layout'/mode/'qjs'
 variants[mode+'-current']=out/mode/'qjs'
meta=dict(rounds=3,pgo=False,lto=False,n=16777216,binaries={k:dict(path=str(v),sha256=hashlib.sha256(v.read_bytes()).hexdigest()) for k,v in variants.items()})
(out/'micro-metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
# Warm every executable once; retain the untimed results as well.
warmup={}
for name,binary in variants.items():
 p=subprocess.run([str(binary),'--std',str(out/'micro.js')],capture_output=True,text=True,check=True);warmup[name]=p.stdout
(out/'micro-warmup.json').write_text(json.dumps(warmup,indent=2)+'\n')
for rnd in range(3):
 names=list(variants);names=names[rnd:]+names[:rnd]
 for name in names:
  start=time.monotonic();p=subprocess.run(['/usr/bin/time','-l',str(variants[name]),'--std',str(out/'micro.js')],capture_output=True,text=True,check=True)
  vals=[json.loads(s) for s in p.stdout.splitlines()];rows.append(dict(round=rnd+1,variant=name,values=vals,seconds=time.monotonic()-start,rusage=p.stderr));(out/'micro-results.json').write_text(json.dumps(rows,indent=2)+'\n');print(rnd+1,name,[(v['name'],v['ms']) for v in vals],flush=True)
summary={}
for mode in ['plain','tos']:
 summary[mode]={}
 for item in rows[0]['values']:
  name=item['name'];ratio=[]
  for rnd in range(1,4):
   a=next(r for r in rows if r['round']==rnd and r['variant']==mode+'-before');b=next(r for r in rows if r['round']==rnd and r['variant']==mode+'-current')
   x=next(v['ms'] for v in a['values'] if v['name']==name);y=next(v['ms'] for v in b['values'] if v['name']==name);ratio.append(y/x)
  summary[mode][name]=dict(elapsed_change_percent=100*(statistics.geometric_mean(ratio)-1),paired_changes_percent=[100*(r-1) for r in ratio])
(out/'micro-summary.json').write_text(json.dumps(summary,indent=2)+'\n');print('MICRO',json.dumps(summary),flush=True)
