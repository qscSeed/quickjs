from pathlib import Path
import json,statistics,random
r=Path('/Users/wangyimin/workspace/meituan/quickjs-ic-bench/arm64-gap-validation-20261108')
frames={'richards':40487,'typescript':10775512};reads={'richards':201871,'typescript':69345168}
def matrix(file,suite,key='ns_per_iteration'):
 rows=json.loads(file.read_text());variants=sorted({x['variant'] for x in rows if x['suite']==suite});rounds=sorted({x['round'] for x in rows if x['suite']==suite})
 return {v:[next(x[key] for x in rows if x['suite']==suite and x['variant']==v and x['round']==i) for i in rounds] for v in variants}
def percentile(a,p):
 a=sorted(a);x=(len(a)-1)*p;i=int(x);f=x-i;return a[i]*(1-f)+a[min(i+1,len(a)-1)]*f
def estimate(values,a,b,gap=None,nboot=10000):
 n=len(values[a]);med=lambda v,idx:statistics.median(values[v][i] for i in idx)
 point=statistics.median(values[a])-statistics.median(values[b]);rng=random.Random(20261108);deltas=[];shares=[]
 for _ in range(nboot):
  ix=[rng.randrange(n) for _ in range(n)];d=med(a,ix)-med(b,ix);deltas.append(d)
  if gap:
   g=med(gap[0],ix)-med(gap[1],ix)
   if g>0:shares.append(d/g*100)
 result={'delta_ns':point,'paired_round_bootstrap95_ns':[percentile(deltas,.025),percentile(deltas,.975)],'positive_rounds':sum(x>y for x,y in zip(values[a],values[b])),'rounds':n}
 if gap:
  g=statistics.median(values[gap[0]])-statistics.median(values[gap[1]]);result.update(gap_ns=g,share_of_gap_percent=point/g*100,bootstrap95_share_percent=[percentile(shares,.025),percentile(shares,.975)])
 return result
out={'method':'difference of medians; resample whole round blocks jointly, 10000 percentile bootstrap repetitions; exploratory interval, not a hardware cost decomposition; no cross-phase time subtraction','workloads':{},'minimal_call':{}}
for suite in frames:
 m=matrix(r/'attribution/runs.json',suite);a=matrix(r/'aligned/runs.json',suite)
 d={'median_ns':{v:statistics.median(xs) for v,xs in m.items()},'frames_per_iteration':frames[suite],'field_reads_per_iteration':reads[suite]}
 for label,x,y in [('property','base','property'),('state_matched','entry','lean'),('state_net','base','lean'),('combined','base','both'),('entry_only','base','entry')]:d[label]=estimate(m,x,y,('base','c'))
 d['state_aligned']=estimate(a,'alignedentry','alignedlean');d['required_ns_per_frame']=d['property']['gap_ns']/frames[suite];d['required_ns_per_read']=d['property']['gap_ns']/reads[suite]
 out['workloads'][suite]=d
for kind in ['void','one']:
 m=matrix(r/'boundary-timing/runs.json',kind,'ns_per_call');out['minimal_call'][kind]={'median_ns':{v:statistics.median(xs) for v,xs in m.items()},'asm_minus_C':estimate(m,'base','c'),'six_field_saving':estimate(m,'entry','lean'),'property_no_execution_control':estimate(m,'base','property')}
for suite,d in out['workloads'].items():
 g=d['property']['gap_ns'];d['hypothetical_minimal_callee_transfer_share_percent']={kind:probe['asm_minus_C']['delta_ns']*frames[suite]/g*100 for kind,probe in out['minimal_call'].items()}
(r/'analysis.json').write_text(json.dumps(out,indent=2)+'\n')
for suite,d in out['workloads'].items():
 print(suite,'gap ns',d['property']['gap_ns'])
 for k in ['property','state_matched','state_net','combined','state_aligned']:print(k,d[k])
 print('hypothetical transfer:',d['hypothetical_minimal_callee_transfer_share_percent'])
for k,d in out['minimal_call'].items():print('micro',k,d['asm_minus_C'])
