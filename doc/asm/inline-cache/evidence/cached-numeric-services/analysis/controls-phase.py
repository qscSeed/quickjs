from pathlib import Path
import subprocess,json,hashlib,re,statistics
R=Path.cwd();O=R/'.obj-cache-cause/controls-phase';O.mkdir(parents=True,exist_ok=True);P=R.parent/'quickjs-llvm-ic';M=R.parent/'quickjs-llvm-ic-metadata/.obj-ic-metadata';C=R/'.obj-ic-noalloc';B=R.parent/'quickjs-llvm-builtins/.obj-validation-fixed'
stub=R/'.obj-cache-cause/phase-counters.c';subprocess.run(['clang','-O2','-c',str(stub),'-o',str(O/'checkpoint-stubs.o')],check=True)
names=['baseline','parent','store-bypass','keyed-bypass'];libs={'baseline':B/'tos/libquickjs.a','parent':M/'tos/libquickjs.a','store-bypass':R/'.obj-cache-cause/store-bypass/libquickjs.a','keyed-bypass':R/'.obj-cache-cause/keyed-bypass/libquickjs.a'};inputs={n:(R.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode' if n=='baseline' else M/'plain/bytecode') for n in names};manifest={}
for n in names:
 subprocess.run(['clang',str(P/'.obj-ic-shape-work/fixed-driver.o'),str(O/'checkpoint-stubs.o'),str(libs[n]),'-lm','-lpthread','-ldl','-o',str(O/n)],check=True);manifest[n]=dict(binary_sha256=hashlib.sha256((O/n).read_bytes()).hexdigest(),library_sha256=hashlib.sha256(libs[n].read_bytes()).hexdigest(),library=str(libs[n]),bytecodes=str(inputs[n]))
 for_run=[str(O/n),'--run',str(inputs[n]),'--suite','Richards'];p=subprocess.run(for_run,capture_output=True,text=True,check=True);(O/('warmup-'+n+'.log')).write_text(p.stdout+p.stderr)
rows=[]
for rnd,order in enumerate([names,names[::-1],names[1:]+names[:1]],1):
 for suite in ['Typescript','Splay','CodeLoad','Crypto']:
  for n in order:
   assert "'AC Power'" in subprocess.check_output(['pmset','-g','batt'],text=True)
   processes=subprocess.check_output(['ps','-Ao','comm'],text=True).splitlines();assert not any('/Visual Studio Code.app/' in x and x.endswith('/rg') for x in processes)
   cmd=['/usr/bin/time','-l',str(O/n),'--run',str(inputs[n]),'--suite',suite];p=subprocess.run(cmd,capture_output=True,text=True,timeout=180);assert p.returncode==0 and 'bytecode_files_loaded=21 source_files_loaded=0' in p.stderr,p.stdout+p.stderr
   phases=[json.loads(l[6:]) for l in p.stderr.splitlines() if l.startswith('PHASE ')];assert len(phases)==2 and [x['phase'] for x in phases]==['setup','suite']
   (O/(str(rnd)+'-'+n+'-'+suite+'.log')).write_text(p.stdout+p.stderr);usage={m[2]:int(m[1]) for m in re.finditer(r'^\s*(\d+)\s+(maximum resident set size|instructions retired|cycles elapsed|involuntary context switches)\s*$',p.stderr,re.M)};assert 'instructions retired' in usage and 'cycles elapsed' in usage
   rows.append(dict(round=rnd,variant=n,suite=suite,command=cmd,usage=usage,phases=phases));(O/'runs.json').write_text(json.dumps(rows,indent=2)+'\n');print('FIXED',rnd,n,suite,usage,flush=True)
summary={}
phase_summary={}
for suite in ['Typescript','Splay','CodeLoad','Crypto']:
 summary[suite]={}
 for before,after in [('baseline','parent'),('parent','store-bypass'),('parent','keyed-bypass'),('baseline','store-bypass'),('baseline','keyed-bypass')]:
  summary[suite][before+'-to-'+after]={}
  for metric in ['instructions retired','cycles elapsed']:
   a=[x['usage'][metric] for x in rows if x['variant']==before and x['suite']==suite];b=[x['usage'][metric] for x in rows if x['variant']==after and x['suite']==suite];ratios=[y/x for x,y in zip(a,b)];summary[suite][before+'-to-'+after][metric]=dict(before=a,after=b,change_percent=100*(statistics.geometric_mean(ratios)-1),pairs=[100*(x-1) for x in ratios])
for suite in ['Typescript','Splay','CodeLoad','Crypto']:
 phase_summary[suite]={}
 for phase in ['setup','suite']:
  phase_summary[suite][phase]={}
  for before,after in [('baseline','parent'),('parent','store-bypass'),('parent','keyed-bypass'),('baseline','store-bypass'),('baseline','keyed-bypass')]:
   phase_summary[suite][phase][before+'-to-'+after]={}
   for metric in ['instructions','cycles','user_time_raw','system_time_raw','footprint_end']:
    a=[next(z for z in x['phases'] if z['phase']==phase)[metric] for x in rows if x['variant']==before and x['suite']==suite];b=[next(z for z in x['phases'] if z['phase']==phase)[metric] for x in rows if x['variant']==after and x['suite']==suite];ratios=[y/x for x,y in zip(a,b)];phase_summary[suite][phase][before+'-to-'+after][metric]=dict(before=a,after=b,change_percent=100*(statistics.geometric_mean(ratios)-1),pairs=[100*(x-1) for x in ratios])
(O/'results.json').write_text(json.dumps(dict(scope='UNSCORED cached ABI fixed two original bodies; original21 workloads/checks; process and PHASE counters: constructor-to-wrapper setup, wrapper-to-pre-context-free suite including selected setup/teardown; no hot diagnostic counters',manifest=manifest,summary=summary,phase_summary=phase_summary,samples=rows),indent=2)+'\n');print('CACHED FIXED WORK COUNTERS COMPLETE',flush=True)
