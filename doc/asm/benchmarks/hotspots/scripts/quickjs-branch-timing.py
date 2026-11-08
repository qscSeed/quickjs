from pathlib import Path
import subprocess,json,statistics,hashlib
r=Path('/Users/wangyimin/workspace/meituan/quickjs-ic-bench/arm64-hotspots-20261108');runs=[]
for suite in ['micro-inline','richards','typescript']:
 for round_id in range(3):
  for v in (['branch','asm'] if round_id%2 else ['asm','branch']):
   bc=r/'micro-inline' if suite=='micro-inline' else r.parent/'arm64-bytecode-20261108/bytecode'
   n='5000' if suite=='micro-inline' else '1000' if suite=='richards' else '2'
   cmd=[str(r/f'bin/focus-{v}'),str(bc),'typescript' if suite=='typescript' else 'richards',n,'30' if suite!='typescript' else '1',str(r/'logs/branch.ready')]
   p=subprocess.run(cmd,capture_output=True,text=True,timeout=120);(r/f'logs/branch-{suite}-{round_id+1}-{v}.log').write_text(p.stdout+p.stderr)
   f=dict(x.split('=',1) for x in p.stdout.strip().split());assert p.returncode==0 and f['success']=='1'
   runs.append(dict(suite=suite,variant=v,round=round_id+1,ns_per_iteration=float(f['ns_per_iteration']),command=cmd,binary_sha256=hashlib.sha256((r/f'bin/focus-{v}').read_bytes()).hexdigest()))
   (r/'branch-runs.json').write_text(json.dumps(runs,indent=2)+'\n');print(suite,round_id+1,v,f['ns_per_iteration'],flush=True)
s={suite:{v:statistics.median(x['ns_per_iteration'] for x in runs if x['suite']==suite and x['variant']==v) for v in ['asm','branch']} for suite in ['micro-inline','richards','typescript']}
(r/'branch-summary.json').write_text(json.dumps(s,indent=2)+'\n')
