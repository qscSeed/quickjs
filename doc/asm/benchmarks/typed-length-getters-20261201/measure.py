from pathlib import Path
import hashlib,json,math,statistics,subprocess,time
ROOT=Path(__file__).resolve().parents[4];OUT=ROOT/'.obj-getter-work';BC=ROOT.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode'
variants={'before':'.obj-builtin-v2','length':'.obj-getter-v1','getter':'.obj-getter-v2'}
rows=[];bins={m+'-'+v:ROOT/d/m/'candidate' for m in ['plain','tos'] for v,d in variants.items()}
hashes={k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in bins.items()}
for rnd in range(3):
 modes=['plain','tos'] if rnd%2==0 else ['tos','plain']
 order=list(variants);order=order[rnd:]+order[:rnd]
 for mode in modes:
  for v in order:
   p=subprocess.run([str(bins[mode+'-'+v]),'--run',str(BC),'--suite','Gameboy'],capture_output=True,text=True,timeout=180)
   (OUT/'logs'/f'gameboy-{rnd+1}-{mode}-{v}.log').write_text(p.stdout+p.stderr)
   assert p.returncode==0,(p.stdout,p.stderr)
   assert 'bytecode_files_loaded=21 source_files_loaded=0' in p.stderr
   import re
   score=int(re.search(r'^Gameboy: (\d+)$',p.stdout,re.M)[1]);rows.append(dict(round=rnd+1,mode=mode,variant=v,score=score))
   (OUT/'gameboy-progress.json').write_text(json.dumps(rows,indent=2)+'\n');print('GAMEBOY',rnd+1,mode,v,score,flush=True)
summary={}
for mode in ['plain','tos']:
 a={v:[r['score'] for r in rows if (r['mode'],r['variant'])==(mode,v)] for v in variants}
 summary[mode]={'scores':a,'geometric_means':{v:statistics.geometric_mean(x) for v,x in a.items()}}
 for v,ref in [('length','before'),('getter','before'),('getter','length')]:summary[mode][v+'/'+ref]={'score_change_percent':100*(statistics.geometric_mean(n/o for o,n in zip(a[ref],a[v]))-1),'paired_changes_percent':[100*(n/o-1) for o,n in zip(a[ref],a[v])]}
assert hashes=={k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in bins.items()}
(OUT/'gameboy-results.json').write_text(json.dumps(dict(samples=rows,summary=summary,binary_sha256=hashes,bytecode_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in BC.glob('*.qbc')},pgo=False,lto=False,iterations='original adaptive Octane',head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()),indent=2)+'\n');print(json.dumps(summary,indent=2),flush=True)
# Separate fixed-work micro cohort; no profiler/build overlaps either cohort.
rows=[];checks={}
for rnd in range(6):
 for mode in (['plain','tos'] if rnd%2==0 else ['tos','plain']):
  for v in (['before','getter'] if rnd%2==0 else ['getter','before']):
   p=ROOT/variants[v]/mode/'qjs';r=subprocess.run([str(p),str(OUT/'micro.js')],capture_output=True,text=True,check=True,timeout=60)
   for line in r.stdout.splitlines():
    x=json.loads(line);assert checks.setdefault(x['name'],x['crc'])==x['crc'];rows.append(dict(round=rnd+1,mode=mode,variant=v,**x))
 (OUT/'micro-progress.json').write_text(json.dumps(rows,indent=2)+'\n');print('MICRO ROUND',rnd+1,flush=True)
summary={}
for mode in ['plain','tos']:
 summary[mode]={}
 for case in checks:
  a={v:[r['ms'] for r in rows if (r['mode'],r['name'],r['variant'])==(mode,case,v)] for v in ['before','getter']};logs=[math.log(n/o) for o,n in zip(a['before'],a['getter'])];m=statistics.mean(logs);h=2.570582*statistics.stdev(logs)/math.sqrt(len(logs))
  summary[mode][case]=dict(elapsed_change_percent=100*math.expm1(m),paired_log_t95_percent=[100*math.expm1(m-h),100*math.expm1(m+h)],ms=a)
(OUT/'micro-results.json').write_text(json.dumps(dict(samples=rows,summary=summary),indent=2)+'\n');print(json.dumps(summary,indent=2),flush=True)
