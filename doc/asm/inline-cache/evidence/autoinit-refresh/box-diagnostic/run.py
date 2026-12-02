from pathlib import Path
import subprocess,json,re,hashlib,os,time
R=Path.cwd();D=R/'.obj-ic-autoinit/box-diagnostic';prof=subprocess.check_output(['xcrun','--find','llvm-profdata'],text=True).strip();rows=[]
for rnd in range(1,5):
 for version in ['parent','current']:
  source=R/('.obj-ic-probe-counts' if version=='parent' else '.obj-ic-autoinit-counts')
  for mode in ['plain','tos']:
   base=D/f'{rnd}-{version}-{mode}';raw=base.with_suffix('.profraw');data=base.with_suffix('.profdata');text=base.with_suffix('.txt')
   command=[str(D/version/mode),'--run',str(R/'.obj-ic-vector/plain/bytecode'),'--suite','Box2D']
   started=time.monotonic();run=subprocess.run(command,capture_output=True,text=True,timeout=180,env={**os.environ,'LLVM_PROFILE_FILE':str(raw)});log=run.stdout+run.stderr;base.with_suffix('.log').write_text(log)
   assert run.returncode==0 and 'bytecode_files_loaded=21 source_files_loaded=0' in log,log
   stats=json.loads(re.search(r'IC_STATS (\{.*\})',run.stderr)[1])
   subprocess.run([prof,'merge','-o',str(data),str(raw)],check=True)
   with text.open('w') as f:subprocess.run([prof,'show','--all-functions','--counts','--text',str(data)],stdout=f,check=True)
   mapping=json.loads((source/mode/'mapping.json').read_text());counts={}
   for chunk in text.read_text().split('\n\n'):
    lines=chunk.strip().splitlines()
    if not lines:continue
    item=mapping[lines[0]];values=[int(x) for x in lines[6:]];assert len(values)==len(item['blocks'])
    counts[item['function']]={b['block']:v for b,v in zip(item['blocks'],values)}
   row=dict(scope='UNSCORED 2 deterministic Box2D body runs plus 21-file setup; initial-registry and exact probe counters',round=rnd,version=version,mode=mode,seconds=time.monotonic()-started,command=command,stats=stats,counts=counts,binary_sha256=hashlib.sha256((D/version/mode).read_bytes()).hexdigest());rows.append(row)
   (D/'results.json').write_text(json.dumps(rows,indent=2)+'\n');print(rnd,version,mode,stats,flush=True)
