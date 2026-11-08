from pathlib import Path
import subprocess,json,statistics,hashlib,time
r=Path('/Users/wangyimin/workspace/meituan/quickjs-ic-bench/arm64-hotspots-20261108');runs=[];vs=['c','asm','branch']
meta=dict(started=time.strftime('%Y-%m-%dT%H:%M:%S%z'),rounds=5,variants=vs,scope='fixed-work diagnostics, not official Octane scores',power_start=subprocess.check_output(['pmset','-g','batt'],text=True),thermal_start=subprocess.check_output(['pmset','-g','therm'],text=True),binary_sha256={v:hashlib.sha256((r/f'bin/focus-{v}').read_bytes()).hexdigest() for v in vs})
(r/'branch-confirm-metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
for suite in ['richards','typescript']:
 for i in range(5):
  order=vs[i%3:]+vs[:i%3]
  for v in order:
   cmd=[str(r/f'bin/focus-{v}'),str(r.parent/'arm64-bytecode-20261108/bytecode'),suite,'1000' if suite=='richards' else '2','30' if suite=='richards' else '1',str(r/'logs/confirm.ready')]
   p=subprocess.run(cmd,capture_output=True,text=True,timeout=120);(r/f'logs/confirm-{suite}-{i+1}-{v}.log').write_text(p.stdout+p.stderr)
   f=dict(x.split('=',1) for x in p.stdout.strip().split());assert p.returncode==0 and f['success']=='1'
   runs.append(dict(suite=suite,round=i+1,variant=v,ns_per_iteration=float(f['ns_per_iteration']),command=cmd))
   (r/'branch-confirm-runs.json').write_text(json.dumps(runs,indent=2)+'\n');print(suite,i+1,v,f['ns_per_iteration'],flush=True)
summary={}
for suite in ['richards','typescript']:
 vals={v:[x['ns_per_iteration'] for x in runs if x['suite']==suite and x['variant']==v] for v in vs};med={v:statistics.median(x) for v,x in vals.items()}
 summary[suite]={v:dict(ns_per_iteration=med[v],values=vals[v],speed_over_c=med['c']/med[v],speed_over_asm=med['asm']/med[v],cv_percent=statistics.stdev(vals[v])/statistics.mean(vals[v])*100) for v in vs}
(r/'branch-confirm-summary.json').write_text(json.dumps(summary,indent=2)+'\n');meta.update(finished=time.strftime('%Y-%m-%dT%H:%M:%S%z'),power_end=subprocess.check_output(['pmset','-g','batt'],text=True),thermal_end=subprocess.check_output(['pmset','-g','therm'],text=True));(r/'branch-confirm-metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
