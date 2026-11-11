#!/usr/bin/env python3
"""Reconstruct actual RMS and attribute recorded intervals without rerunning JS."""
from pathlib import Path
import argparse,json,math,gzip
PHASE={1:'setup',2:'warmup',3:'measurement',4:'framework'}
def analyze(path):
 raw=path.read_bytes();d=json.loads(gzip.decompress(raw) if path.suffix=='.gz' else raw);points=d['points'];samples=[]
 assert not d['overflow'] and len(points)==d['samples']+1 and d['samples']>0,path
 for before,after in zip(points,points[1:]):
  begin,end=before[0],after[0];wall=end-begin;cpu=after[1]-before[1]
  gc=[g for g in d['gc'] if g['begin']<end and g['end']>begin]
  samples.append({'wall_ms':wall,'cpu_ms':cpu,'phase':PHASE.get(after[2],str(after[2])),
    'GC_overlap_wall_ms':sum(max(0,min(end,g['end'])-max(begin,g['begin'])) for g in gc),
    'GC_heap_bytes':[g['size'] for g in gc]})
 total=sum(s['wall_ms']**2 for s in samples)
 reconstructed=math.floor(math.sqrt(total/len(samples))*10000+0.5)
 assert reconstructed==d['reported_rms'],(path,reconstructed,d['reported_rms'])
 assert math.isclose(total,d['squares'],rel_tol=1e-10,abs_tol=1e-6),(path,total,d['squares'])
 result={'samples':len(samples),'reported_RMS_ms':d['reported_rms']/10000,
   'predicted_latency_score':math.floor(273951400/d['reported_rms']+0.5),
   'thread_CPU_RMS_ms':math.sqrt(sum(s['cpu_ms']**2 for s in samples)/len(samples)),
   'wall_square_sum_ms2':total,'phases':{},'GC_overlap_sample_count':sum(s['GC_overlap_wall_ms']>0 for s in samples),
   'GC_overlap_square_share_percent':100*sum(s['wall_ms']**2 for s in samples if s['GC_overlap_wall_ms']>0)/total,
   'top_intervals':sorted(samples,key=lambda s:s['wall_ms'],reverse=True)[:10]}
 for name in PHASE.values():
  phase=[s for s in samples if s['phase']==name]
  if not phase:continue
  result['phases'][name]={'samples':len(phase),'mean_wall_ms':sum(s['wall_ms'] for s in phase)/len(phase),
    'RMS_wall_ms':math.sqrt(sum(s['wall_ms']**2 for s in phase)/len(phase)),
    'RMS_cpu_ms':math.sqrt(sum(s['cpu_ms']**2 for s in phase)/len(phase)),
    'square_share_percent':100*sum(s['wall_ms']**2 for s in phase)/total,'max_wall_ms':max(s['wall_ms'] for s in phase)}
 result['setup_GC']=[{**g,'wall_ms':g['end']-g['begin'],'cpu_ms':g['cpu_end']-g['cpu_begin']} for g in d['gc'] if g['phase']==1]
 result['run_GC_count']=sum(g['phase'] in (2,3) for g in d['gc'])
 previous=[g for g in d['gc'] if g['end']<=points[0][0]]
 result['last_GC_before_setup']=previous[-1] if previous else None
 return result
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('directory',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 result={}
 for file in sorted(a.directory.glob('*.json*')):
  if file.name in ('metadata.json','runs.json','proof.json','analysis.json'):continue
  raw=file.read_bytes();data=json.loads(gzip.decompress(raw) if file.suffix=='.gz' else raw)
  if 'points' not in data:continue
  result[file.name.removesuffix('.gz')]=analyze(file)
 a.output.write_text(json.dumps(result,indent=2)+'\n')
 print('Validated exact original RMS for',len(result),'recordings')
