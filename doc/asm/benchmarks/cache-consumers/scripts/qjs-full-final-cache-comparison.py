from pathlib import Path
import subprocess,shutil,json,hashlib,time,threading,re,statistics,math,os,importlib.util,sys
sys.dont_write_bytecode=True
root=Path('/Users/wangyimin/workspace/meituan/quickjs');src=root.parent/'quickjs-ic-bench/arm64-cache-loads-20261109';r=src/'full';(r/'bin').mkdir(parents=True,exist_ok=True);(r/'logs').mkdir(exist_ok=True);(r/'runtime').mkdir(exist_ok=True)
assert not (r/'runs.json').exists(),'never overwrite a cohort'

for name in ['field','asm']:shutil.copy2(src/f'bin/octane-{name}',r/f'bin/octane-{name}')
shutil.copy2(root.parent/'quickjs-ic-bench/arm64-original-bytecode-20261108/bin/octane-c',r/'bin/octane-c')
subprocess.run(['clang','-O2','-g',str(root/'tools/octane-bytecode.c'),str(root.parent/'quickjs-ic-bench/arm64-gap-validation-20261108/base/libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(r/'bin/octane-before')],check=True)
bc=root.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode';manifest=json.loads((bc.parent/'manifest.json').read_text())
for name,d in manifest.items():assert hashlib.sha256((bc/name).read_bytes()).hexdigest()==d['sha256']
spec=importlib.util.spec_from_file_location('bench',root/'tools/bench-octane-bytecode.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);expected=module.EXPECTED
binaries={n:r/f'bin/octane-{n}' for n in ['c','before','field','asm']};ids={n:hashlib.sha256(p.read_bytes()).hexdigest() for n,p in binaries.items()}
meta={'base_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip(),'candidate_sources_sha256':json.loads((src/'final-source-sha256.json').read_text()),'binary_sha256':ids,'bytecode_manifest':manifest,'rounds':5,'mode':'unmodified full Octane, serialized bytecode, no source-script loading; intrinsic eval/new Function unchanged','optimization':'execution path only; same GC and 8 MiB stack limit as original harness; field/asm use cached property reads and producer fallthrough; asm also enables cached dense-array reads; no IC/tracing/sanitizers/LTO','clock_monitor':'real-time delta versus monotonic delta every 50 ms, reject discontinuity above 100 ms','started':time.strftime('%Y-%m-%dT%H:%M:%S%z'),'power_start':subprocess.check_output(['pmset','-g','batt'],text=True),'thermal_start':subprocess.check_output(['pmset','-g','therm'],text=True)}
(r/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n');runs=[];excluded=[]
for round_id in range(1,6):
 labels=list(binaries);off=(round_id-1)%len(labels)
 for name in labels[off:]+labels[:off]:
  assert hashlib.sha256(binaries[name].read_bytes()).hexdigest()==ids[name]
  for attempt in range(1,4):
   stop=threading.Event();events=[]
   def monitor():
    prev=(time.time(),time.monotonic())
    while not stop.wait(.05):
     cur=(time.time(),time.monotonic());dr=cur[0]-prev[0];dm=cur[1]-prev[1]
     if abs(dr-dm)>.1:events.append({'real_delta':dr,'mono_delta':dm,'at':cur[0]})
     prev=cur
   thread=threading.Thread(target=monitor);thread.start();cmd=[str(binaries[name]),'--run',str(bc)];start=time.monotonic();print('RUN',round_id,name,'attempt',attempt,flush=True)
   try:p=subprocess.run(cmd,cwd=r/'runtime',capture_output=True,text=True,env={**os.environ,'TZ':'UTC'},timeout=300)
   finally:stop.set();thread.join()
   output=p.stdout+p.stderr;(r/f'logs/{round_id:02}-{name}-{attempt}.log').write_text(output)
   scores={m[1]:float(m[2]) for m in re.finditer(r'^(.+): ([0-9]+(?:\.[0-9]+)?)\s*$',output,re.M)}
   backend='c' if name=='c' else 'aarch64-asm' if name=='before' else 'aarch64-asm-tos';valid=p.returncode==0 and set(scores)==expected and f'backend={backend} bytecode_files_loaded=21 source_files_loaded=0' in output
   row={'round':round_id,'variant':name,'attempt':attempt,'command':cmd,'returncode':p.returncode,'seconds':time.monotonic()-start,'scores':scores,'clock_jumps':events,'correctness_valid':valid}
   assert valid,(name,output)
   if events:
    excluded.append(row);(r/'excluded.json').write_text(json.dumps(excluded,indent=2)+'\n');print('EXCLUDED clock discontinuity',events,flush=True);assert attempt<3;continue
   runs.append(row);(r/'runs.json').write_text(json.dumps(runs,indent=2)+'\n');print('SCORE',round_id,name,scores['Score (version 9)'],flush=True);break
summary={}
for workload in sorted(expected):
 values={n:[x['scores'][workload] for x in runs if x['variant']==n] for n in binaries};med={n:statistics.median(x) for n,x in values.items()}
 summary[workload]={'median':med,'values':values,'asm_over_c':med['asm']/med['c'],'asm_over_before':med['asm']/med['before'],'asm_over_field':med['asm']/med['field'],'field_over_c':med['field']/med['c'],'field_over_before':med['field']/med['before'],'cv_percent':{n:statistics.stdev(x)/statistics.mean(x)*100 for n,x in values.items()}}
(r/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');meta.update(finished=time.strftime('%Y-%m-%dT%H:%M:%S%z'),power_end=subprocess.check_output(['pmset','-g','batt'],text=True),thermal_end=subprocess.check_output(['pmset','-g','therm'],text=True));(r/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n');print(json.dumps(summary['Score (version 9)'],indent=2),flush=True)
