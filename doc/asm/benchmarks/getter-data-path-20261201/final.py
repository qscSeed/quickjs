from pathlib import Path
import hashlib,json,math,re,statistics,subprocess
ROOT=Path(__file__).resolve().parents[4];OUT=ROOT/'.obj-getter-diagnosis'
variants={'length':ROOT/'.obj-getter-v1','getter':ROOT/'.obj-getter-v2','patched':OUT,'fixed':ROOT/'.obj-getter-v3'}
def candidate(mode,v):return OUT/(mode+'-patched')/'candidate' if v=='patched' else variants[v]/mode/'candidate'
rows=[]
for rnd in range(3):
 for mode in (['plain','tos'] if rnd%2==0 else ['tos','plain']):
  order=list(variants);order=order[rnd:]+order[:rnd]
  if rnd%2:order=order[::-1]
  for v in order:
   binary=candidate(mode,v);r=subprocess.run(['/usr/bin/time','-l',str(binary),'--run',str(OUT/'bytecode-12'),'--suite','Gameboy'],capture_output=True,text=True,timeout=180)
   assert r.returncode==0,(r.stdout,r.stderr)
   (OUT/f'final-{rnd+1}-{mode}-{v}.log').write_text(r.stdout+r.stderr)
   phase=dict(json.loads(re.search(r'^GAMEBOY_PHASES (.+)$',r.stdout,re.M)[1]))
   rows.append(dict(round=rnd+1,mode=mode,variant=v,usec=phase['Gameboy'],instructions=int(re.search(r'(\d+)\s+instructions retired',r.stderr)[1]),cycles=int(re.search(r'(\d+)\s+cycles elapsed',r.stderr)[1]),involuntary_switches=int(re.search(r'(\d+)\s+involuntary context switches',r.stderr)[1])))
   (OUT/'final-progress.json').write_text(json.dumps(rows,indent=2)+'\n');print(rnd+1,mode,v,round(rows[-1]['usec'],1),flush=True)
summary={}
for mode in ['plain','tos']:
 summary[mode]={};a={v:[r for r in rows if (r['mode'],r['variant'])==(mode,v)] for v in variants}
 for v,ref in [('getter','length'),('patched','getter'),('fixed','getter'),('fixed','length')]:
  summary[mode][v+'/'+ref]={}
  for k in ['usec','instructions','cycles']:
   logs=[math.log(n[k]/o[k]) for o,n in zip(a[ref],a[v])];m=statistics.mean(logs);h=4.302653*statistics.stdev(logs)/math.sqrt(3)
   summary[mode][v+'/'+ref][k]=dict(change_percent=100*math.expm1(m),paired_log_t95_percent=[100*math.expm1(m-h),100*math.expm1(m+h)],values={z:[r[k] for r in x] for z,x in a.items() if z in [v,ref]})
(OUT/'final-results.json').write_text(json.dumps(dict(samples=rows,summary=summary,binary_sha256={mode+'-'+v:hashlib.sha256(candidate(mode,v).read_bytes()).hexdigest() for mode in ['plain','tos'] for v in variants},iterations=12),indent=2)+'\n')
print(json.dumps(summary,indent=2),flush=True)
# Check that the shared getter optimization remains useful after the cold split.
script=ROOT/'.obj-getter-work/micro.js';rows=[];checks={}
for rnd in range(6):
 for mode in (['plain','tos'] if rnd%2==0 else ['tos','plain']):
  for v in (['before','fixed'] if rnd%2==0 else ['fixed','before']):
   binary=ROOT/('.obj-builtin-v2' if v=='before' else '.obj-getter-v3')/mode/'qjs'
   r=subprocess.run([str(binary),str(script)],capture_output=True,text=True,check=True,timeout=60)
   for line in r.stdout.splitlines():
    x=json.loads(line);assert checks.setdefault(x['name'],x['crc'])==x['crc'];rows.append(dict(round=rnd+1,mode=mode,variant=v,**x))
 (OUT/'final-micro-progress.json').write_text(json.dumps(rows,indent=2)+'\n');print('MICRO',rnd+1,flush=True)
summary={}
for mode in ['plain','tos']:
 summary[mode]={}
 for case in checks:
  a={v:[r['ms'] for r in rows if (r['mode'],r['name'],r['variant'])==(mode,case,v)] for v in ['before','fixed']};logs=[math.log(n/o) for o,n in zip(a['before'],a['fixed'])];m=statistics.mean(logs);h=2.570582*statistics.stdev(logs)/math.sqrt(6)
  summary[mode][case]=dict(elapsed_change_percent=100*math.expm1(m),paired_log_t95_percent=[100*math.expm1(m-h),100*math.expm1(m+h)],ms=a)
(OUT/'final-micro-results.json').write_text(json.dumps(dict(samples=rows,summary=summary,script_sha256=hashlib.sha256(script.read_bytes()).hexdigest()),indent=2)+'\n');print(json.dumps(summary,indent=2),flush=True)
