#!/usr/bin/env python3
"""Run serial diagnostics, preserving every sample; these are not official scores."""
from pathlib import Path
import argparse,hashlib,json,os,re,subprocess,time
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('build',type=Path);p.add_argument('output',type=Path);p.add_argument('--bytecode-dir',type=Path,required=True)
p.add_argument('--clock-only',action='store_true');p.add_argument('--full',action='store_true');p.add_argument('--rounds',type=int,default=2);a=p.parse_args()
build=a.build.resolve();out=a.output.resolve();bc=a.bytecode_dir.resolve();out.mkdir(parents=True,exist_ok=False)
assert a.rounds>=1
suffix='clock' if a.clock_only else 'gc'
variants=[('base215',False),('final250',False),('base215',True),('final250',True)]
orders=[variants if i%2==0 else list(reversed(variants)) for i in range(a.rounds)]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
meta={'mode':__doc__,'started':time.strftime('%Y-%m-%dT%H:%M:%S%z'),'suffix':suffix,'full':a.full,
 'order':orders,'bytecode_sha256':{p.name:digest(p) for p in bc.glob('*.qbc')},
 'binary_sha256':{v:digest(build/(v+'-'+suffix)) for v in ('base215','final250')},
 'GC_reset_threshold_bytes':64*1024*1024,'power_start':subprocess.check_output(['pmset','-g','batt'],text=True),'thermal_start':subprocess.check_output(['pmset','-g','therm'],text=True)}
assert len(meta['bytecode_sha256'])==21
(out/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n');runs=[]
for round,order in enumerate(orders,1):
 for v,reset in order:
  name=f'{round}-{v}-'+('reset' if reset else 'natural')
  env={k:val for k,val in os.environ.items() if not k.startswith('QJS_SPLAY_')}
  env.update(QJS_SPLAY_DIAG=str(out/(name+'.json')),TZ='UTC')
  if not a.full:env['QJS_SPLAY_PREFIX']='1'
  if reset:env['QJS_SPLAY_RESET_GC']=str(meta['GC_reset_threshold_bytes'])
  command=[str(build/(v+'-'+suffix)),'--run',str(bc)]
  if not a.full:command+=['--suite','Splay']
  begin=time.monotonic();r=subprocess.run(command,capture_output=True,text=True,env=env,timeout=180)
  (out/(name+'.log')).write_text(r.stdout+r.stderr)
  score={k:float(val) for k,val in re.findall(r'^(.+): ([0-9]+(?:\.[0-9]+)?)$',r.stdout,re.M)}
  assert r.returncode==0 and 'SplayLatency' in score and 'bytecode_files_loaded=21 source_files_loaded=0' in r.stderr,(name,r.stderr)
  d=json.loads((out/(name+'.json')).read_text());assert not d['overflow'] and len(d['points'])==d['samples']+1
  runs.append({'round':round,'variant':v,'reset':reset,'suffix':suffix,'full':a.full,'name':name,'command':command,'scores':score,'elapsed_seconds':time.monotonic()-begin})
  (out/'runs.json').write_text(json.dumps(runs,indent=2)+'\n')
  print(round,v,'reset' if reset else 'natural','Splay',score['Splay'],'Latency',score['SplayLatency'],flush=True)
meta['finished']=time.strftime('%Y-%m-%dT%H:%M:%S%z');meta['power_end']=subprocess.check_output(['pmset','-g','batt'],text=True);meta['thermal_end']=subprocess.check_output(['pmset','-g','therm'],text=True)
for v in ('base215','final250'):assert digest(build/(v+'-'+suffix))==meta['binary_sha256'][v]
(out/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
