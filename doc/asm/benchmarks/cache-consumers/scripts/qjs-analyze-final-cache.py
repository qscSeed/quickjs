from pathlib import Path
import json,statistics,random
root=Path('/Users/wangyimin/workspace/meituan/quickjs');r=root.parent/'quickjs-ic-bench/arm64-cache-loads-20261109/full';rows=json.loads((r/'runs.json').read_text());assert len(rows)==20 and all(x['correctness_valid'] and not x['clock_jumps'] for x in rows)
d={(x['round'],x['variant']):x['scores']['Score (version 9)'] for x in rows};result={};random.seed(20261109)
for a,b in [('asm','c'),('asm','before'),('asm','field'),('field','c'),('field','before')]:
 boot=[]
 for _ in range(10000):
  ids=random.choices(range(1,6),k=5);boot.append(statistics.median(d[i,a] for i in ids)/statistics.median(d[i,b] for i in ids))
 boot.sort();result[f'{a}/{b}']={'ratio_of_medians':statistics.median(d[i,a] for i in range(1,6))/statistics.median(d[i,b] for i in range(1,6)),'wins':sum(d[i,a]>d[i,b] for i in range(1,6)),'paired_whole_round_bootstrap_95':[boot[249],boot[9749]]}
(r/'score-analysis.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
s=json.loads((r/'summary.json').read_text())
for k,x in s.items():
 if k!='Score (version 9)':print(k,x['median'],round((x['asm_over_c']-1)*100,2),round((x['asm_over_before']-1)*100,2))
