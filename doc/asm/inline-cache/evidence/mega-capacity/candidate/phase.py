from pathlib import Path
import argparse,subprocess,json,hashlib,re,statistics
from environment import checked_run
p=argparse.ArgumentParser();p.add_argument('--instructions-only',action='store_true');args=p.parse_args()
R=Path.cwd();O=R/'.obj-capacity/phase';M=R.parent/'quickjs-llvm-ic-metadata/.obj-ic-metadata';names=['parent','current'];inputs={n:M/'plain/bytecode' for n in names};manifest=json.loads((O/'manifest.json').read_text())
rows=[];watch=[]
for rnd,order in enumerate([names,names[::-1],names[1:]+names[:1]],1):
 for suite in ['Typescript','Splay','CodeLoad','Gameboy','Richards','DeltaBlue','Crypto','NavierStokes']:
  for n in order:
   assert "'AC Power'" in subprocess.check_output(['pmset','-g','batt'],text=True)
   processes=subprocess.check_output(['ps','-Ao','comm'],text=True).splitlines();assert not any('/Visual Studio Code.app/' in x and x.endswith('/rg') for x in processes)
   assert hashlib.sha256((O/n).read_bytes()).hexdigest()==manifest[n]['sha256']
   cmd=['/usr/bin/time','-l',str(O/n),'--run',str(inputs[n]),'--suite',suite];p=checked_run(cmd,O/(str(rnd)+'-'+n+'-'+suite+'.log'),watch);assert p['returncode']==0 and 'bytecode_files_loaded=21 source_files_loaded=0' in p['stderr'],p['stdout']+p['stderr']
   phases=[json.loads(l[6:]) for l in p['stderr'].splitlines() if l.startswith('PHASE ')];assert len(phases)==2 and [x['phase'] for x in phases]==['setup','suite']
   usage={m[2]:int(m[1]) for m in re.finditer(r'^\s*(\d+)\s+(maximum resident set size|instructions retired|cycles elapsed|involuntary context switches)\s*$',p['stderr'],re.M)};assert 'instructions retired' in usage and 'cycles elapsed' in usage
   rows.append(dict(round=rnd,variant=n,suite=suite,command=cmd,usage=usage,phases=phases,before=p['before'],after=p['after'],noise=p['noise']));(O/'runs.json').write_text(json.dumps(rows,indent=2)+'\n');print('FIXED',rnd,n,suite,usage,flush=True)
   if p['noise'] and not args.instructions_only:
    (O/'invalid-cohort.json').write_text(json.dumps(dict(reason='unrelated CPU activity',sample=rows[-1],retained_samples=len(rows)),indent=2)+'\n');raise RuntimeError('Whole fixed-work cohort invalidated by interference; all samples retained')
summary={}
phase_summary={}
for suite in ['Typescript','Splay','CodeLoad','Gameboy','Richards','DeltaBlue','Crypto','NavierStokes']:
 summary[suite]={}
 for before,after in [('parent','current')]:
  summary[suite][before+'-to-'+after]={}
  for metric in (['instructions retired'] if args.instructions_only else ['instructions retired','cycles elapsed']):
   a=[x['usage'][metric] for x in rows if x['variant']==before and x['suite']==suite];b=[x['usage'][metric] for x in rows if x['variant']==after and x['suite']==suite];ratios=[y/x for x,y in zip(a,b)];summary[suite][before+'-to-'+after][metric]=dict(before=a,after=b,change_percent=100*(statistics.geometric_mean(ratios)-1),pairs=[100*(x-1) for x in ratios])
for suite in ['Typescript','Splay','CodeLoad','Gameboy','Richards','DeltaBlue','Crypto','NavierStokes']:
 phase_summary[suite]={}
 for phase in ['setup','suite']:
  phase_summary[suite][phase]={}
  for before,after in [('parent','current')]:
   phase_summary[suite][phase][before+'-to-'+after]={}
   for metric in (['instructions','footprint_end'] if args.instructions_only else ['instructions','cycles','user_time_raw','system_time_raw','footprint_end']):
    a=[next(z for z in x['phases'] if z['phase']==phase)[metric] for x in rows if x['variant']==before and x['suite']==suite];b=[next(z for z in x['phases'] if z['phase']==phase)[metric] for x in rows if x['variant']==after and x['suite']==suite];ratios=[y/x for x,y in zip(a,b)];phase_summary[suite][phase][before+'-to-'+after][metric]=dict(before=a,after=b,change_percent=100*(statistics.geometric_mean(ratios)-1),pairs=[100*(x-1) for x in ratios])
(O/'results.json').write_text(json.dumps(dict(scope='UNSCORED cached ABI, fixed two original bodies; phase includes selected setup/teardown; compare 3012801 runtime to expanded shared-cache capacity contract 13; no diagnostic counters or PGO/LTO',timing_accepted=not args.instructions_only,timing_note='GUI interference: instructions-only diagnostic; raw cycles/times retained but not accepted' if args.instructions_only else 'Quiet preflight and all process observations clear',manifest=manifest,summary=summary,phase_summary=phase_summary,samples=rows),indent=2)+'\n');print('CACHED FIXED WORK COUNTERS COMPLETE; '+('TIMING NOT ACCEPTED' if args.instructions_only else 'QUIET COHORT'),flush=True)
