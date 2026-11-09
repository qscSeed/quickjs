from pathlib import Path
import sys
sys.dont_write_bytecode=True
import subprocess,json,hashlib,time,threading,re,statistics,os,importlib.util
root=Path('/Users/wangyimin/workspace/meituan/quickjs');d=root.parent/'quickjs-ic-bench/arm64-small-apply-20261109';r=d/'full';(r/'logs').mkdir(parents=True);(r/'runtime').mkdir();bc=root.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode';manifest=json.loads((bc.parent/'manifest.json').read_text());variants=['c___','befr','on__']
for n,a in manifest.items():assert hashlib.sha256((bc/n).read_bytes()).hexdigest()==a['sha256']
spec=importlib.util.spec_from_file_location('bench',root/'tools/bench-octane-bytecode.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);expected=module.EXPECTED
bins={n:d/f'bin/octane-{n}' for n in variants};ids={n:hashlib.sha256(p.read_bytes()).hexdigest() for n,p in bins.items()}
meta={'mode':'six-round complete-suite candidate comparison; per-component acceptance required','rounds':6,'sources':json.loads((d/'source-sha256.json').read_text()),'binaries':ids,'bytecode_manifest':manifest,'gc_stack_warmup':'unchanged original GC, 8 MiB stack, original warmup, no source-script loading, intrinsic eval/new Function unchanged','started':time.strftime('%Y-%m-%dT%H:%M:%S%z')};(r/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n');rows=[];excluded=[]
for i in range(6):
 for n in variants[i%3:]+variants[:i%3]:
  assert hashlib.sha256(bins[n].read_bytes()).hexdigest()==ids[n]
  for attempt in range(1,4):
   stop=threading.Event();events=[]
   def monitor():
    prev=time.time()-time.monotonic()
    while not stop.wait(.05):
     cur=time.time()-time.monotonic()
     if abs(cur-prev)>.1:events.append(cur-prev)
     prev=cur
   t=threading.Thread(target=monitor);t.start();cmd=['qjs-bytecode-bench','--run',str(bc)];started=time.monotonic();path=r/f'logs/{i+1}-{n}-{attempt}.log';print('RUN',i+1,n,attempt,flush=True)
   try:
    with path.open('w') as log:p=subprocess.run(cmd,executable=str(bins[n]),cwd=r/'runtime',stdout=log,stderr=subprocess.STDOUT,env={**os.environ,'TZ':'UTC'},timeout=300)
   finally:stop.set();t.join()
   output=path.read_text();scores={m[1]:float(m[2]) for m in re.finditer(r'^(.+): ([0-9]+(?:\.[0-9]+)?)\s*$',output,re.M)};backend='c' if n=='c___' else 'aarch64-asm' if n=='befr' else 'aarch64-asm-tos';valid=p.returncode==0 and set(scores)==expected and f'backend={backend} bytecode_files_loaded=21 source_files_loaded=0' in output;row={'round':i+1,'variant':n,'attempt':attempt,'command':cmd,'returncode':p.returncode,'seconds':time.monotonic()-started,'scores':scores,'clock_jumps':events,'correctness_valid':valid};assert valid,(n,output)
   if events:
    excluded.append(row);(r/'excluded.json').write_text(json.dumps(excluded,indent=2)+'\n');assert attempt<3;print('EXCLUDED clock discontinuity',events,flush=True);continue
   rows.append(row);(r/'runs.json').write_text(json.dumps(rows,indent=2)+'\n');print('SCORE',i+1,n,scores['Score (version 9)'],flush=True);break
summary={}
for case in sorted(expected):
 values={n:[a['scores'][case] for a in rows if a['variant']==n] for n in variants};med={n:statistics.median(x) for n,x in values.items()};summary[case]={'values':values,'median':med,'asm_over_c':med['on__']/med['c___'],'asm_over_before':med['on__']/med['befr']}
(r/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');meta['finished']=time.strftime('%Y-%m-%dT%H:%M:%S%z');(r/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n');print(json.dumps({k:{'vs_c':round((v['asm_over_c']-1)*100,2),'vs_before':round((v['asm_over_before']-1)*100,2)} for k,v in summary.items()},indent=2),flush=True)
