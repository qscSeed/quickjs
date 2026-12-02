from pathlib import Path
import os,subprocess,json,time,hashlib
root=Path.cwd();out=root/'.obj-ic-primary-publication';base=root.parent/'quickjs-llvm-builtins/.obj-validation-20261201';rows=[]
for mode in ['plain','tos','c']:
 p=out/mode;(p/'markers').mkdir(exist_ok=True)
 config=(base/('plain-fixed' if mode=='c' else mode+'-fixed')/'test262.conf').read_text().replace(str(base/('plain-fixed' if mode=='c' else mode+'-fixed')),str(p))
 (p/'test262.conf').write_text(config);(p/'errors.txt').write_text('')
 command=[str(p/'run-test262'),'-c',str(p/'test262.conf'),'-a','-T','4','-q','-t','-u','-r','none']
 print('BEGIN',mode,flush=True);start=time.monotonic()
 with (p/'test262.log').open('w') as log:
  run=subprocess.run(command,stdout=log,stderr=subprocess.STDOUT,env={**os.environ,'QJS_TEST262_PROGRESS_DIR':str(p/'markers'),'QJS_TEST262_ERROR_LOG':str(p/'live-errors.txt')},timeout=300)
 text=(p/'test262.log').read_text();same=(p/'errors.txt').read_bytes()==(base/'upstream/errors.txt').read_bytes()
 row=dict(mode=mode,returncode=run.returncode,seconds=time.monotonic()-start,summary=text.strip(),exact_upstream_failures=same,binary_sha256=hashlib.sha256((p/'run-test262').read_bytes()).hexdigest(),command=command);rows.append(row)
 (out/'test262-results.json').write_text(json.dumps(rows,indent=2)+'\n');print(row,flush=True)
 assert run.returncode==0 and '19/52644 errors' in text and same
