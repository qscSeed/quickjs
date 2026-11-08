from pathlib import Path
import json,random,statistics
r=Path('/Users/wangyimin/workspace/meituan/quickjs-ic-bench/arm64-ras-js-calls-20261108');runs=json.loads((r/'focus/runs.json').read_text());rng=random.Random(822)
out={'method':'difference of medians; exploratory whole-round paired bootstrap, 10000 resamples of 5 rounds; one machine, not a hardware attribution','workloads':{}}
for suite in ['richards','typescript']:
 vals={v:[x['ns_per_iteration'] for x in runs if x['suite']==suite and x['variant']==v] for v in ['before','slow','br','asm']};med={v:statistics.median(x) for v,x in vals.items()};contrasts={}
 for name,a,b in [('ret_saving','br','asm'),('direct_excess','asm','slow'),('legacy_excess','asm','before')]:
  boot=[]
  for j in range(10000):
   idx=[rng.randrange(5) for _ in range(5)];boot.append(statistics.median(vals[a][i] for i in idx)-statistics.median(vals[b][i] for i in idx))
  boot.sort();contrasts[name]={'delta_ns':med[a]-med[b],'percent_of_control':100*(med[a]/med[b]-1),'exploratory95_ns':[boot[250],boot[9749]],'positive_rounds':sum(x>y for x,y in zip(vals[a],vals[b]))}
 out['workloads'][suite]={'median_ns':med,'contrasts':contrasts}
(r/'analysis.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
