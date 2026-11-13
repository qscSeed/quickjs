#!/usr/bin/env python3
"""Serial fixed-work paired diagnostics; preserve all samples and CPU time."""
import argparse,hashlib,json,os,resource,statistics,subprocess,time
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--variant',action='append',required=True);p.add_argument('--case',action='append');p.add_argument('--rounds',type=int,default=3);p.add_argument('--iterations',type=int,default=500000);a=p.parse_args()
root=Path.cwd();source=Path(__file__).with_name('micro.js').resolve();out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);(out/'logs').mkdir()
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
variants={k:Path(v).resolve() for k,v in (x.split('=',1) for x in a.variant)}
cases=a.case or ['loop','call0','call1','method3','missing','locals8','constructor'];labels=list(variants);runs=[]
meta={'source_sha256':digest(source),'engine_commit':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'iterations':a.iterations,'rounds':a.rounds,'cases':cases,'binaries':{k:{'path':str(v),'sha256':digest(v)} for k,v in variants.items()},'started':time.strftime('%Y-%m-%dT%H:%M:%S%z'),'order':'alternate forward/reverse within each case; rotate case order by round','command':'qjs micro.js CASE ITERATIONS; no PGO, no simultaneous compiler/benchmark jobs'}
(out/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
for r in range(a.rounds):
 order=labels if r%2==0 else list(reversed(labels));case_order=cases[r%len(cases):]+cases[:r%len(cases)]
 for case in case_order:
  for label in order:
   binary=variants[label];assert digest(binary)==meta['binaries'][label]['sha256']
   usage=resource.getrusage(resource.RUSAGE_CHILDREN);start=time.monotonic()
   result=subprocess.run([str(binary),str(source),case,str(a.iterations)],capture_output=True,text=True,timeout=120,env={**os.environ,'TZ':'UTC'})
   elapsed=time.monotonic()-start;end=resource.getrusage(resource.RUSAGE_CHILDREN)
   (out/'logs'/f'{r+1}-{case}-{label}.log').write_text(result.stdout+result.stderr)
   assert result.returncode==0,(case,label,result.stderr)
   d=json.loads(result.stdout);assert d['name']==case and d['n']==a.iterations
   d.update(round=r+1,variant=label,process_wall_ms=elapsed*1000,process_cpu_ms=((end.ru_utime-usage.ru_utime)+(end.ru_stime-usage.ru_stime))*1000)
   runs.append(d);(out/'runs.json').write_text(json.dumps(runs,indent=2)+'\n')
  print(r+1,case,{label:runs[-len(order)+i]['wall_ms'] for i,label in enumerate(order)},flush=True)
summary={}
for case in cases:
 x=[x for x in runs if x['name']==case];assert len({x['checksum'] for x in x})==1,(case,'checksum mismatch')
 summary[case]={label:{key:{'median':statistics.median([z[key] for z in x if z['variant']==label]),'samples':[z[key] for z in x if z['variant']==label]} for key in ['wall_ms','process_cpu_ms','process_wall_ms']} for label in labels}
(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');meta['finished']=time.strftime('%Y-%m-%dT%H:%M:%S%z');(out/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
