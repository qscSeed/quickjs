from pathlib import Path
import json,statistics,random
r=Path('/Users/wangyimin/workspace/meituan/quickjs-ic-bench/arm64-gap-validation-20261108');analysis=json.loads((r/'analysis.json').read_text())
def pct(xs,p):
 a=sorted(xs);q=(len(a)-1)*p;i=int(q);f=q-i;return a[i]*(1-f)+a[min(i+1,len(a)-1)]*f
def calc(rows,variants):
 rounds=sorted({x['round'] for x in rows});m={(v,k):[next(x['ns_per_inner_call'] for x in rows if x['variant']==v and x['kind']==k and x['round']==i) for i in rounds] for v in variants for k in ['js','native']}
 def point(v,ix):
  md=lambda name,kind:statistics.median(m[name,kind][i] for i in ix)
  return (md(v,'js')-md(v,'native'))-(md('c','js')-md('c','native'))
 out={};n=len(rounds)
 for v in variants:
  if v=='c':continue
  rng=random.Random(20261108);boot=[point(v,[rng.randrange(n) for _ in range(n)]) for _ in range(10000)]
  d=point(v,range(n));out[v]={'difference_in_differences_ns':d,'paired_round_bootstrap95_ns':[pct(boot,.025),pct(boot,.975)],'positive_rounds':sum((m[v,'js'][i]-m[v,'native'][i])>(m['c','js'][i]-m['c','native'][i]) for i in range(n)),'rounds':n,'hypothetical_transfer_share_percent':{s:d*w['frames_per_iteration']/w['property']['gap_ns']*100 for s,w in analysis['workloads'].items()}}
 return out
rows=json.loads((r/'jsedge-timing/runs.json').read_text());out={'direct':calc(rows,['c','base','property','entry','lean','both'])}
rows=json.loads((r/'methodedge-timing/runs.json').read_text())
for suite in ['method0','method1']:out[suite]=calc([x for x in rows if x['suite']==suite],['c','base','entry','lean'])
(r/'callprobe-analysis.json').write_text(json.dumps({'estimand':'backend x callee-kind interaction: (ASM JS - ASM native) - (C JS - C native); synthetic caller, same bytecode across target modes; transfer percentages are conditional estimates, not workload causal shares','results':out},indent=2)+'\n')
for k,d in out.items():print(k,d['base'])
