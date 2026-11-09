from pathlib import Path
import json,hashlib,subprocess,os,time,statistics,re,threading
root=Path('/Users/wangyimin/workspace/meituan/quickjs');d=root.parent/'quickjs-ic-bench/arm64-numeric-paths-20261109/constructors';out=d/'raytrace-screen';out.mkdir();(out/'logs').mkdir();bc=root.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode';variants=['c','before','previous','off','on'];rows=[]
(out/'metadata.json').write_text(json.dumps({'rounds':5,'mode':'isolated original suite diagnostic, no counters','binaries':{n:hashlib.sha256((d/f'bin/suite-{n}').read_bytes()).hexdigest() for n in variants},'bytecode':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in bc.glob('*.qbc')}},indent=2)+'\n')
for i in range(5):
 for n in variants[i:]+variants[:i]:
  jumps=[];done=threading.Event()
  def monitor():
   prev=time.time()-time.monotonic()
   while not done.wait(.02):
    now=time.time()-time.monotonic()
    if abs(now-prev)>.1:jumps.append(now-prev)
    prev=now
  t=threading.Thread(target=monitor);t.start();cmd=[str(d/f'bin/suite-{n}'),str(bc),'RayTrace']
  try:p=subprocess.run(cmd,capture_output=True,text=True,env={**os.environ,'TZ':'UTC'},timeout=120)
  finally:done.set();t.join()
  output=p.stdout+p.stderr;(out/f'logs/{i+1}-{n}.log').write_text(output);m=re.search(r'^RayTrace: ([0-9.]+)$',output,re.M)
  assert p.returncode==0 and m and 'source_files_loaded=0' in output and 'success=1' in output and not jumps,(n,output,jumps)
  rows.append({'round':i+1,'variant':n,'score':float(m[1]),'clock_jumps':jumps});(out/'runs.json').write_text(json.dumps(rows,indent=2)+'\n');print(i+1,n,m[1],flush=True)
summary={n:{'values':[x['score'] for x in rows if x['variant']==n]} for n in variants}
for n,a in summary.items():a['median']=statistics.median(a['values'])
(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary),flush=True)
