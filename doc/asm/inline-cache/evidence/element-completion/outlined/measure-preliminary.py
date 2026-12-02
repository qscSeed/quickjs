from pathlib import Path
import subprocess,json,hashlib,statistics,datetime,re,time,os,signal
R=Path.cwd();O=R/'.obj-elements-outline';M=R.parent/'quickjs-llvm-ic-metadata/.obj-ic-metadata/plain/bytecode';variants=['pre_sparse','parent','current'];rows=[];micro=[];sources={str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [*R.glob('quickjs*.inc'),*R.glob('quickjs*.h'),R/'quickjs.c',*sorted((R/'tools/asmgen').glob('*.py')),R/'tools/asmgen/contract.json',R/'tests/test_asm_sparse.c',O/'dense-work.c']};bins=[O/group/v for group in ['micro','phase'] for v in variants];binaries={str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in bins};start=datetime.datetime.now().astimezone()
def environment():return dict(power=subprocess.check_output(['pmset','-g','batt'],text=True),thermal=subprocess.check_output(['pmset','-g','therm'],text=True),processes=subprocess.check_output(['ps','-Ao','pid,ppid,pcpu,comm'],text=True))
meta=dict(started=start.isoformat(),parent='5ac716c',pre_sparse='d4e4fe6',source_sha256=sources,binary_sha256=binaries,scope='Separate unscored cached dense loops: 4M indexed reads/writes with exact checks; fixed original workload phases include selected setup/teardown; three rotating rounds; no PGO/LTO or diagnostic counters',environment_start=environment());assert "'AC Power'" in meta['environment_start']['power'];(O/'preliminary-metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
def run(cmd,path):
 p=subprocess.Popen(list(map(str,cmd)),stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True);tick=time.monotonic()
 while True:
  try:out,err=p.communicate(timeout=3);break
  except subprocess.TimeoutExpired:
   rg=[x for x in subprocess.check_output(['ps','-Ao','comm'],text=True).splitlines() if '/Visual Studio Code.app/' in x and x.endswith('/rg')]
   if len(rg)>16 or time.monotonic()-tick>180:
    p.terminate();out,err=p.communicate();path.write_text(out+err);raise RuntimeError('competing searches or timeout; cohort not accepted')
 path.write_text(out+err);assert p.returncode==0,out+err;return out,err
for rnd,order in enumerate([variants,variants[::-1],variants[1:]+variants[:1]],1):
 for operation in ['read','write']:
  for v in order:
   assert "'AC Power'" in environment()['power'];out,err=run([O/'micro'/v,operation],O/'micro'/f'{rnd}-{v}-{operation}.log');x=json.loads(out);assert x['iterations']==4000000;micro.append(dict(round=rnd,variant=v,**x));(O/'micro-runs.json').write_text(json.dumps(micro,indent=2)+'\n');print('DENSE',rnd,v,x,flush=True)
for rnd,order in enumerate([variants,variants[::-1],variants[1:]+variants[:1]],1):
 for suite in ['NavierStokes','Crypto','Typescript','Splay','Gameboy']:
  for v in order:
   assert "'AC Power'" in environment()['power'];cmd=[O/'phase'/v,'--run',M,'--suite',suite];out,err=run(cmd,O/'phase'/f'{rnd}-{v}-{suite}.log');assert 'bytecode_files_loaded=21 source_files_loaded=0' in err
   phases=[json.loads(l[6:]) for l in err.splitlines() if l.startswith('PHASE ')];assert len(phases)==2;phase=next(x for x in phases if x['phase']=='suite');rows.append(dict(round=rnd,variant=v,suite=suite,phases=phases));(O/'phase-runs.json').write_text(json.dumps(rows,indent=2)+'\n');print('PHASE',rnd,v,suite,{k:phase[k] for k in ['instructions','cycles']},flush=True)
summary={}
for group,data,labels in [('micro',micro,['read','write']),('phase',rows,['NavierStokes','Crypto','Typescript','Splay','Gameboy'])]:
 summary[group]={}
 for label in labels:
  summary[group][label]={}
  for before,after in [('pre_sparse','parent'),('parent','current'),('pre_sparse','current')]:
   result={}
   for metric in ['instructions','cycles']:
    def values(v):
     rr=[x for x in data if x['variant']==v and x['operation' if group=='micro' else 'suite']==label]
     return [(x if group=='micro' else next(z for z in x['phases'] if z['phase']=='suite'))[metric] for x in rr]
    a=values(before);b=values(after);pairs=[100*(v/u-1) for u,v in zip(a,b)];result[metric]=dict(before=a,after=b,change_percent=100*(statistics.geometric_mean(v/u for u,v in zip(a,b))-1),paired_percent=pairs,per_indexed_operation_difference=[(v-u)/4000000 for u,v in zip(a,b)] if group=='micro' else None)
   summary[group][label][before+'-to-'+after]=result
end=datetime.datetime.now().astimezone();events=[]
for line in subprocess.check_output(['pmset','-g','log'],text=True).splitlines():
 if re.search(r'\b(?:Sleep|DarkWake|Wake)\s{2,}',line):
  try:t=datetime.datetime.strptime(line[:25],'%Y-%m-%d %H:%M:%S %z')
  except ValueError:continue
  if start.replace(microsecond=0)<=t<=end:events.append(line)
assert not events,events;assert all(hashlib.sha256((R/n).read_bytes()).hexdigest()==h for n,h in sources.items());assert all(hashlib.sha256((R/n).read_bytes()).hexdigest()==h for n,h in binaries.items());meta.update(finished=end.isoformat(),sleep_wake_events=events,environment_end=environment());(O/'preliminary-results.json').write_text(json.dumps(dict(metadata=meta,summary=summary,micro_samples=micro,phase_samples=rows),indent=2)+'\n');print('PRELIMINARY COMPLETE',json.dumps(summary),flush=True)
