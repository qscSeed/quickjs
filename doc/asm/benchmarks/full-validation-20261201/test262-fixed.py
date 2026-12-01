import subprocess
from pathlib import Path
import hashlib,json,os,re,subprocess,time
ROOT=Path(subprocess.check_output(['git','rev-parse','--show-toplevel'],text=True).strip());OUT=ROOT/'.obj-validation-20261201';records=[]
for mode in ['plain-fixed','tos-fixed']:
 p=OUT/mode;start=time.monotonic();cmd=[str(p/'run-test262'),'-c',str(p/'test262.conf'),'-a','-T','4','-q','-t','-u','-r','none']
 env={**os.environ,'QJS_TEST262_PROGRESS_DIR':str(p/'markers'),'QJS_TEST262_ERROR_LOG':str(p/'failures-live.txt')}
 print('BEGIN TEST262',mode,flush=True)
 with (p/'full.log').open('w') as f:
  process=subprocess.Popen(cmd,stdout=f,stderr=subprocess.STDOUT,text=True,env=env,cwd=ROOT)
  while process.poll() is None:
   time.sleep(5)
   marks=[]
   for m in sorted((p/'markers').glob('*.txt')):
    try:marks.append(dict(thread=m.stem,line=m.read_text().strip(),mtime=m.stat().st_mtime))
    except FileNotFoundError:pass
   progress=dict(mode=mode,pid=process.pid,elapsed_seconds=time.monotonic()-start,markers=marks)
   (OUT/'test262-fixed-progress.json').write_text(json.dumps(progress,indent=2)+'\n')
   # Stop only our own runner if the entire suite has made no test progress.
   if marks and time.time()-max(m['mtime'] for m in marks)>300:
    process.kill();process.wait();progress['stalled']=True;(p/'stall.json').write_text(json.dumps(progress,indent=2)+'\n');break
 log=(p/'full.log').read_text();m=re.search(r'Result: (\d+)/(\d+) errors?(.*)',log)
 row=dict(mode=mode,command=cmd,returncode=process.returncode,elapsed_seconds=time.monotonic()-start,summary=m[0] if m else None,binary_sha256=hashlib.sha256((p/'run-test262').read_bytes()).hexdigest())
 if m:row.update(failed=int(m[1]),tested=int(m[2]))
 records.append(row);(OUT/'test262-fixed-results.json').write_text(json.dumps(records,indent=2)+'\n');print('END TEST262',mode,json.dumps(row),flush=True)
 if process.returncode!=0 or not m:raise RuntimeError('test262 did not finish: '+mode+'; see markers and full.log')
print('TEST262 COMPLETE',flush=True)
