from pathlib import Path
import subprocess,json,os,re,hashlib,time
from counts import read_counts
R=Path.cwd();O=R/'.obj-ic-suite-inventory';D=O/'workloads';D.mkdir(exist_ok=True);rows=[]
prof=subprocess.check_output(['xcrun','--find','llvm-profdata'],text=True).strip()
for rnd in range(1,2):
 for suite in ['Richards','DeltaBlue','Crypto','RayTrace','EarleyBoyer','Splay','NavierStokes','PdfJS','Mandreel','Box2D','zlib']:
  for mode in (['plain','tos'] if rnd!=2 else ['tos','plain']):
   name=f'{rnd}-{mode}-{suite}';base=D/name;raw=base.with_suffix('.profraw');data=base.with_suffix('.profdata');text=base.with_suffix('.txt')
   print('BEGIN',name,flush=True);command=[str(O/mode/'fixed-octane'),'--run',str(R/'.obj-ic-vector/plain/bytecode'),'--suite',suite]
   started=time.monotonic();run=subprocess.run(command,capture_output=True,text=True,timeout=180,env={**os.environ,'LLVM_PROFILE_FILE':str(raw)})
   log=run.stdout+run.stderr;base.with_suffix('.log').write_text(log)
   assert run.returncode==0 and 'bytecode_files_loaded=21 source_files_loaded=0' in run.stderr,log
   subprocess.run([prof,'merge','-o',str(data),str(raw)],check=True)
   with text.open('w') as out:subprocess.run([prof,'show','--all-functions','--counts','--text',str(data)],stdout=out,check=True)
   row=dict(scope='UNSCORED fixed 2 body runs per selected benchmark, no warmup, all 21 bytecodes loaded',round=rnd,mode=mode,suite=suite,command=command,returncode=run.returncode,seconds=time.monotonic()-started,binary_sha256=hashlib.sha256((O/mode/'fixed-octane').read_bytes()).hexdigest(),counts=read_counts(text,mode));rows.append(row)
   (D/'results.json').write_text(json.dumps(rows,indent=2)+'\n');print('END',name,'seconds',round(row['seconds'],2),flush=True)
