import json,statistics,subprocess
from pathlib import Path
r=Path('/Users/wangyimin/workspace/meituan/quickjs-ic-bench/arm64-hotspots-20261108');runs=[]
for round_id in range(3):
 order=[('c','inline'),('c','call'),('asm','inline'),('asm','call')]
 if round_id%2:order.reverse()
 for v,mode in order:
  cmd=[str(r/f'bin/focus-{v}'),str(r/f'micro-{mode}'),'richards','5000','30',str(r/'logs/micro.ready')]
  p=subprocess.run(cmd,capture_output=True,text=True,timeout=120);(r/f'logs/micro-{round_id+1}-{v}-{mode}.log').write_text(p.stdout+p.stderr)
  f=dict(x.split('=',1) for x in p.stdout.strip().split());assert p.returncode==0 and f['success']=='1'
  runs.append(dict(variant=v,mode=mode,round=round_id+1,ns_per_outer=float(f['ns_per_iteration']),command=cmd));(r/'micro-runs.json').write_text(json.dumps(runs,indent=2)+'\n');print(round_id+1,v,mode,f['ns_per_iteration'],flush=True)
summary={v:{mode:statistics.median(x['ns_per_outer'] for x in runs if x['variant']==v and x['mode']==mode) for mode in ['inline','call']} for v in ['c','asm']}
for d in summary.values():d['incremental_ns_per_inner_call']=(d['call']-d['inline'])/10000
(r/'micro-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
