from pathlib import Path
import hashlib,json,math,re,statistics,subprocess
ROOT=Path(__file__).resolve().parents[4];OUT=ROOT/'.obj-getter-diagnosis'
counts={}
for mode in ['plain','tos']:
 p=OUT/(mode+'-counts');labels=json.loads((p/'labels.json').read_text());counts[mode]={}
 for n in [0,1,12]:
  r=subprocess.run([str(p/'candidate'),'--run',str(OUT/('bytecode-'+str(n))),'--suite','Gameboy'],capture_output=True,text=True,timeout=180)
  assert r.returncode==0,(r.stdout,r.stderr)
  (OUT/f'counts-{mode}-{n}.log').write_text(r.stdout+r.stderr)
  values={int(i):int(v) for i,v in re.findall(r'^GETTER_DIAG (\d+) (\d+)$',r.stderr,re.M)};assert len(values)==len(labels)
  counts[mode][str(n)]=[{**label,'count':values[i]} for i,label in enumerate(labels)]
 print('COUNTED',mode,flush=True)
(OUT/'counts.json').write_text(json.dumps(counts,indent=2)+'\n')
# Fixed-work timing uses the untouched executable images for both frozen
# versions. The split variant changes only the IR classification barrier.
bins={mode+'-'+v:p for mode in ['plain','tos'] for v,p in [('length',ROOT/'.obj-getter-v1'/mode/'candidate'),('getter',ROOT/'.obj-getter-v2'/mode/'candidate'),('split',OUT/(mode+'-split')/'candidate')]}
hashes={k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in bins.items()};rows=[]
for rnd in range(6):
 for mode in (['plain','tos'] if rnd%2==0 else ['tos','plain']):
  order=['length','getter','split'];order=order[rnd%3:]+order[:rnd%3]
  if rnd%2:order=order[::-1]
  for v in order:
   r=subprocess.run(['/usr/bin/time','-l',str(bins[mode+'-'+v]),'--run',str(OUT/'bytecode-12'),'--suite','Gameboy'],capture_output=True,text=True,timeout=180)
   assert r.returncode==0,(r.stdout,r.stderr)
   (OUT/f'fixed-{rnd+1}-{mode}-{v}.log').write_text(r.stdout+r.stderr)
   phase=dict(json.loads(re.search(r'^GAMEBOY_PHASES (.+)$',r.stdout,re.M)[1]))
   row=dict(round=rnd+1,mode=mode,variant=v,usec=phase['Gameboy'],instructions=int(re.search(r'(\d+)\s+instructions retired',r.stderr)[1]),cycles=int(re.search(r'(\d+)\s+cycles elapsed',r.stderr)[1]),involuntary_switches=int(re.search(r'(\d+)\s+involuntary context switches',r.stderr)[1]))
   rows.append(row);(OUT/'progress.json').write_text(json.dumps(rows,indent=2)+'\n');print(rnd+1,mode,v,round(row['usec'],2),row['instructions'],flush=True)
summary={}
for mode in ['plain','tos']:
 summary[mode]={}
 a={v:[r for r in rows if (r['mode'],r['variant'])==(mode,v)] for v in ['length','getter','split']}
 for v,ref in [('getter','length'),('split','getter'),('split','length')]:
  summary[mode][v+'/'+ref]={}
  for k in ['usec','instructions','cycles']:
   logs=[math.log(n[k]/o[k]) for o,n in zip(a[ref],a[v])];m=statistics.mean(logs);h=2.570582*statistics.stdev(logs)/math.sqrt(len(logs))
   summary[mode][v+'/'+ref][k]=dict(change_percent=100*math.expm1(m),paired_log_t95_percent=[100*math.expm1(m-h),100*math.expm1(m+h)],values={z:[r[k] for r in x] for z,x in a.items() if z in [v,ref]})
assert hashes=={k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in bins.items()}
(OUT/'results.json').write_text(json.dumps(dict(samples=rows,summary=summary,binary_sha256=hashes,gameboy_iterations=12,bytecode_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (OUT/'bytecode-12').glob('*.qbc')}),indent=2)+'\n');print(json.dumps(summary,indent=2),flush=True)
