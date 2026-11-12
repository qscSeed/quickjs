#!/usr/bin/env python3
"""Decompose archived scores and validate/attribute buffered diagnostics."""
import argparse,json,math,statistics,importlib.util,gzip
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('rms',HERE.parent/'splay-latency-diagnosis-20261111/analyze.py')
rms=importlib.util.module_from_spec(spec);spec.loader.exec_module(rms)
p=argparse.ArgumentParser();p.add_argument('recordings',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
full=json.loads((HERE.parent/'native-continuation-ir-20261112/final-full/runs.json').read_text())
keys=[k for k in full[0]['scores'] if k!='Score (version 9)'];N=len(keys);contribution={}
for key in keys:
 contribution[key]=statistics.mean(math.log(next(x for x in full if x['round']==i and x['variant']=='after_tos')['scores'][key]/next(x for x in full if x['round']==i and x['variant']=='before_tos')['scores'][key]) for i in (1,2))/N
loss=sum(contribution.values())
result={'method':'mean of paired per-round log ratios, each of 17 metrics weighted equally; official raw scores remain unchanged','metrics':N,'paired_geometric_change_percent':100*math.expm1(loss),'contributions':[],'diagnostic_exclusions':[],'recordings':{}}
for key,c in sorted(contribution.items(),key=lambda x:x[1]):
 result['contributions'].append({'metric':key,'log_contribution_percentage_points':c*100,'share_of_net_log_loss_percent':c/loss*100})
for excluded in [['SplayLatency'],['SplayLatency','Splay','RayTrace']]:
 left=[k for k in keys if k not in excluded];s=sum(contribution[k] for k in left)
 result['diagnostic_exclusions'].append({'excluded':excluded,'remaining_normalized_change_percent':100*math.expm1(s*N/len(left)),'neutralized_at_original_weights_change_percent':100*math.expm1(s)})
for path in sorted(a.recordings.glob('*.json*')):
 raw=path.read_bytes();d=json.loads(gzip.decompress(raw) if path.suffix=='.gz' else raw)
 if 'points' not in d:continue
 x=rms.analyze(path);spans={}
 for prev,cur in [('Crypto','RayTrace'),('RegExp','Splay')]:
  begin=next(m for m in d['marks'] if m['text'].startswith(prev+':'));end=next(m for m in d['marks'] if m['text'].startswith(cur+':'))
  gc=[g for g in d['gc'] if begin['wall']<=g['begin']<end['wall']]
  spans[cur]={'wall_ms':end['wall']-begin['wall'],'thread_cpu_ms':end['cpu']-begin['cpu'],'GC_count':len(gc),'GC_wall_ms':sum(g['end']-g['begin'] for g in gc),'GC_cpu_ms':sum(g['cpu_end']-g['cpu_begin'] for g in gc),'score_line':end['text']}
 x['suite_spans']=spans;result['recordings'][path.name.removesuffix('.gz')]=x
assert len(result['recordings'])==4
natural_before=result['recordings']['1-before-natural.json'];natural_after=result['recordings']['1-after-natural.json']
result['natural_observations']={'Splay_measurement_RMS_change_percent':100*(natural_after['phases']['measurement']['RMS_wall_ms']/natural_before['phases']['measurement']['RMS_wall_ms']-1),'largest_setup_GC_ms':{'before':max(x['wall_ms'] for x in natural_before['setup_GC']),'after':max(x['wall_ms'] for x in natural_after['setup_GC'])}}
a.output.write_text(json.dumps(result,indent=2)+'\n')
print('Validated',len(result['recordings']),'exact RMS recordings and decomposed',N,'metrics')
