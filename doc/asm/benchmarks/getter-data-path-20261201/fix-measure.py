from pathlib import Path
import hashlib,json,math,statistics,subprocess,time
ROOT=Path(__file__).resolve().parents[4];OUT=ROOT/'.obj-getter-diagnosis/fix-gameboy';OUT.mkdir(exist_ok=True);(OUT/'logs').mkdir(exist_ok=True);BC=ROOT.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode'
variants={'length':'.obj-getter-v1','getter':'.obj-getter-v2','fixed':'.obj-getter-v3'}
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
 for v,ref in [('getter','length'),('fixed','length'),('fixed','getter')]:summary[mode][v+'/'+ref]={'score_change_percent':100*(statistics.geometric_mean(n/o for o,n in zip(a[ref],a[v]))-1),'paired_changes_percent':[100*(n/o-1) for o,n in zip(a[ref],a[v])]}
assert hashes=={k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in bins.items()}
(OUT/'gameboy-results.json').write_text(json.dumps(dict(samples=rows,summary=summary,binary_sha256=hashes,bytecode_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in BC.glob('*.qbc')},pgo=False,lto=False,iterations='original adaptive Octane',head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()),indent=2)+'\n');print(json.dumps(summary,indent=2),flush=True)
