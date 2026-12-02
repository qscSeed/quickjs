from pathlib import Path
import subprocess,json,hashlib,re,statistics
R=Path.cwd();O=R/'.obj-cache-cause/hardware';O.mkdir(parents=True,exist_ok=True);P=R.parent/'quickjs-llvm-ic';M=R.parent/'quickjs-llvm-ic-metadata/.obj-ic-metadata';C=R/'.obj-ic-noalloc';B=R.parent/'quickjs-llvm-builtins/.obj-validation-fixed'
stub=O/'checkpoint-stubs.c';stub.write_text('void qjs_ic_work_checkpoint(void){}\nvoid qjs_ic_work_dump(void){}\n');subprocess.run(['clang','-O2','-c',str(stub),'-o',str(O/'checkpoint-stubs.o')],check=True)
names=['baseline','parent','current'];libs={'baseline':B/'tos/libquickjs.a','parent':M/'tos/libquickjs.a','current':C/'tos/libquickjs.a'};inputs={n:(R.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode' if n=='baseline' else M/'plain/bytecode') for n in names};manifest={}
for n in names:
 subprocess.run(['clang',str(P/'.obj-ic-shape-work/fixed-driver.o'),str(O/'checkpoint-stubs.o'),str(libs[n]),'-lm','-lpthread','-ldl','-o',str(O/n)],check=True);manifest[n]=dict(binary_sha256=hashlib.sha256((O/n).read_bytes()).hexdigest(),library_sha256=hashlib.sha256(libs[n].read_bytes()).hexdigest(),library=str(libs[n]),bytecodes=str(inputs[n]))
 for_run=[str(O/n),'--run',str(inputs[n]),'--suite','Richards'];p=subprocess.run(for_run,capture_output=True,text=True,check=True);(O/('warmup-'+n+'.log')).write_text(p.stdout+p.stderr)
rows=[]
for rnd,order in enumerate([names,names[::-1],names[1:]+names[:1]],1):
 for suite in ['Typescript','Splay','CodeLoad','Gameboy','Richards','DeltaBlue','Crypto']:
  for n in order:
   assert "'AC Power'" in subprocess.check_output(['pmset','-g','batt'],text=True)
   processes=subprocess.check_output(['ps','-Ao','comm'],text=True).splitlines();assert not any('/Visual Studio Code.app/' in x and x.endswith('/rg') for x in processes)
   cmd=['/usr/bin/time','-l',str(O/n),'--run',str(inputs[n]),'--suite',suite];p=subprocess.run(cmd,capture_output=True,text=True,timeout=180);assert p.returncode==0 and 'bytecode_files_loaded=21 source_files_loaded=0' in p.stderr,p.stdout+p.stderr
   (O/(str(rnd)+'-'+n+'-'+suite+'.log')).write_text(p.stdout+p.stderr);usage={m[2]:int(m[1]) for m in re.finditer(r'^\s*(\d+)\s+(maximum resident set size|instructions retired|cycles elapsed|involuntary context switches)\s*$',p.stderr,re.M)};assert 'instructions retired' in usage and 'cycles elapsed' in usage
   rows.append(dict(round=rnd,variant=n,suite=suite,command=cmd,usage=usage));(O/'runs.json').write_text(json.dumps(rows,indent=2)+'\n');print('FIXED',rnd,n,suite,usage,flush=True)
summary={}
for suite in ['Typescript','Splay','CodeLoad','Gameboy','Richards','DeltaBlue','Crypto']:
 summary[suite]={}
 for before,after in [('baseline','parent'),('parent','current'),('baseline','current')]:
  summary[suite][before+'-to-'+after]={}
  for metric in ['instructions retired','cycles elapsed']:
   a=[x['usage'][metric] for x in rows if x['variant']==before and x['suite']==suite];b=[x['usage'][metric] for x in rows if x['variant']==after and x['suite']==suite];ratios=[y/x for x,y in zip(a,b)];summary[suite][before+'-to-'+after][metric]=dict(before=a,after=b,change_percent=100*(statistics.geometric_mean(ratios)-1),pairs=[100*(x-1) for x in ratios])
(O/'results.json').write_text(json.dumps(dict(scope='UNSCORED cached ABI fixed two original bodies; original21 workloads/checks; process counters INCLUDE setup/teardown; no hot diagnostic counters',manifest=manifest,summary=summary,samples=rows),indent=2)+'\n');print('CACHED FIXED WORK COUNTERS COMPLETE',flush=True)
