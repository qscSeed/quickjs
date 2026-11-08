from pathlib import Path
import subprocess,json,statistics,hashlib
root=Path('/Users/wangyimin/workspace/meituan/quickjs-ic-bench/arm64-hotspots-20261108');bc=root.parent/'arm64-bytecode-20261108/bytecode';runs=[]
for suite in ['richards','typescript']:
 for round_id in range(3):
  for v in (['lookup','asm'] if round_id%2 else ['asm','lookup']):
   cmd=[str(root/f'bin/focus-{v}'),str(bc),suite,'1000' if suite=='richards' else '2','30' if suite=='richards' else '1',str(root/'logs/lookup.ready')]
   p=subprocess.run(cmd,capture_output=True,text=True,timeout=120)
   (root/f'logs/lookup-{suite}-{round_id+1}-{v}.log').write_text(p.stdout+p.stderr)
   f=dict(x.split('=',1) for x in p.stdout.strip().split());assert p.returncode==0 and f['success']=='1'
   runs.append(dict(suite=suite,round=round_id+1,variant=v,ns_per_iteration=float(f['ns_per_iteration']),command=cmd,binary_sha256=hashlib.sha256((root/f'bin/focus-{v}').read_bytes()).hexdigest()))
   (root/'lookup-runs.json').write_text(json.dumps(runs,indent=2)+'\n');print(suite,round_id+1,v,f['ns_per_iteration'],flush=True)
summary={s:{v:statistics.median(r['ns_per_iteration'] for r in runs if r['suite']==s and r['variant']==v) for v in ['asm','lookup']} for s in ['richards','typescript']}
(root/'lookup-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
