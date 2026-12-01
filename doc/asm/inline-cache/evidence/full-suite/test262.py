from pathlib import Path
import hashlib,json,os,re,subprocess,time
R=Path.cwd();O=R/'.obj-ic-acceptance-20261201';D=O/'test262';D.mkdir(exist_ok=True);B=R.parent/'quickjs-llvm-builtins/.obj-validation-20261201';rows=[]
provenance=json.loads((O/'provenance.json').read_text())
config=(B/'upstream/test262.conf').read_text();errors_path=str(B/'upstream/errors.txt');assert errors_path in config
for name in ['upstream','plain-baseline','tos-baseline','plain-current','tos-current']:
 p=D/name;p.mkdir(exist_ok=True);(p/'markers').mkdir(exist_ok=True)
 (p/'test262.conf').write_text(config.replace(errors_path,str(p/'errors.txt')));(p/'errors.txt').write_text('')
 runner=O/name/'run-test262';command=[str(runner),'-c',str(p/'test262.conf'),'-a','-T','4','-q','-t','-u','-r','none']
 assert hashlib.sha256(runner.read_bytes()).hexdigest()==provenance['variants'][name]['test262_sha256']
 print('BEGIN TEST262',name,flush=True);start=time.monotonic()
 with (p/'full.log').open('w') as f:
  run=subprocess.run(command,stdout=f,stderr=subprocess.STDOUT,timeout=600,env={**os.environ,'QJS_TEST262_PROGRESS_DIR':str(p/'markers'),'QJS_TEST262_ERROR_LOG':str(p/'failures-live.txt')})
 text=(p/'full.log').read_text();m=re.search(r'Result: (\d+)/(\d+) errors?, (\d+) excluded, (\d+) skipped',text);assert run.returncode==0 and m,text
 err=(p/'errors.txt').read_bytes();ref=(D/'upstream/errors.txt').read_bytes();old=set(ref.decode().splitlines());new=set(err.decode().splitlines());introduced=sorted(new-old);resolved=sorted(old-new)
 row=dict(variant=name,command=command,returncode=run.returncode,elapsed_seconds=time.monotonic()-start,failed=int(m[1]),tested=int(m[2]),excluded=int(m[3]),skipped=int(m[4]),summary=m[0],binary_sha256=hashlib.sha256(runner.read_bytes()).hexdigest(),errors_sha256=hashlib.sha256(err).hexdigest(),exact_upstream_failures=err==ref,introduced=introduced,resolved=resolved)
 assert row['binary_sha256']==provenance['variants'][name]['test262_sha256']
 rows.append(row);(D/'results.json').write_text(json.dumps(rows,indent=2)+'\n');print('END TEST262',json.dumps(row),flush=True)
 assert row['tested']==52644 and row['excluded']==47 and row['skipped']==903,row
 if name!='upstream':assert not introduced and err==ref,row
print('TEST262 COMPLETE: no introduced failures',flush=True)
