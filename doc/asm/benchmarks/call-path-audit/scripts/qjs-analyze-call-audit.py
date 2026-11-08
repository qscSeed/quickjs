from pathlib import Path
import json,statistics,random
r=Path('/Users/wangyimin/workspace/meituan/quickjs-ic-bench/arm64-call-path-audit-20261108');runs=json.loads((r/'factorial-focus/runs.json').read_text());out={'method':'five-round rotated serial cohort; medians, joint round bootstrap 10000 repetitions; exploratory intervals, not additive hardware attribution','suites':{}};rng=random.Random(922)
for suite in ['richards','typescript']:
 vals={v:[x['ns_per_iteration'] for x in runs if x['suite']==suite and x['variant']==v] for v in ['slow','base','restore','nosync','both']};med={v:statistics.median(x) for v,x in vals.items()};effects={}
 for name,a,b in [('restore_saves','base','restore'),('sync_saves','base','nosync'),('combined_saves','base','both'),('remaining_excess','both','slow')]:
  boot=[]
  for _ in range(10000):
   idx=[rng.randrange(5) for _ in range(5)];boot.append(statistics.median(vals[a][i] for i in idx)-statistics.median(vals[b][i] for i in idx))
  boot.sort();effects[name]={'delta_ns':med[a]-med[b],'exploratory95_ns':[boot[250],boot[9749]],'positive_rounds':sum(x>y for x,y in zip(vals[a],vals[b]))}
 effects['combined_saves']['percent_of_base_time']=100*(1-med['both']/med['base']);effects['combined_saves']['point_fraction_of_matched_direct_gap_percent']=100*(med['base']-med['both'])/(med['base']-med['slow']);effects['remaining_excess']['percent_of_slow']=100*(med['both']/med['slow']-1)
 out['suites'][suite]={'median_ns':med,'effects':effects}
(r/'analysis.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
