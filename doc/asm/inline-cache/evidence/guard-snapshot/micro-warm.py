from pathlib import Path
import subprocess,json,hashlib,statistics
def power():return subprocess.check_output(['pmset','-g','batt'],text=True)
R=Path.cwd();O=R/'.obj-ic-guard-snapshot';D=O/'micro-warm';D.mkdir(exist_ok=True)
names=[m+'-'+s for m in ['plain','tos'] for s in ['parent','current']]
bins={n:(R/'.obj-ic-shrink' if n.endswith('parent') else O)/n.split('-')[0]/'qjs' for n in names}
meta={n:dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for n,p in bins.items()};rows=[]
for rnd,order in enumerate([names,names[::-1],names[2:]+names[:2]],1):
 for name in order:
  assert "'AC Power'" in power()
  p=subprocess.run([bins[name],O/'micro-warm.mjs'],capture_output=True,text=True,check=True)
  assert "'AC Power'" in power()
  (D/f'{rnd}-{name}.log').write_text(p.stdout+p.stderr)
  for line in p.stdout.splitlines():rows.append(dict(round=rnd,variant=name,**json.loads(line)))
summary={k:{m:100*(statistics.geometric_mean(r['ns_per_iteration'] for r in rows if r['kind']==k and r['variant']==m+'-current')/statistics.geometric_mean(r['ns_per_iteration'] for r in rows if r['kind']==k and r['variant']==m+'-parent')-1) for m in ['plain','tos']} for k in ['mono','poly','mega','keyed','prototype','proto_method','own_method','builtin_method','store','keyed_store','empty_call','constant']}
(D/'results.json').write_text(json.dumps(dict(binaries=meta,samples=rows,elapsed_changes_percent=summary),indent=2)+'\n');print(summary)
