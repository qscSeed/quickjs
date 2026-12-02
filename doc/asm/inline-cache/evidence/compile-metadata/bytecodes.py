from pathlib import Path
import subprocess,json,hashlib
R=Path.cwd();O=R/'.obj-ic-metadata';rows=[]
for mode in ('plain','tos','c'):
 D=O/mode/'bytecode';D.mkdir(exist_ok=True)
 p=subprocess.run([str(O/mode/'octane'),'--compile',str(R.parent/'quickjs-ic-bench/octane'),str(D)],capture_output=True,text=True,check=True);(O/(mode+'-bytecode.log')).write_text(p.stdout+p.stderr)
 files=sorted(D.glob('*.qbc'));assert len(files)==21
 for f in files:
  assert f.read_bytes()[0]==7
  rows.append(dict(mode=mode,file=f.name,bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
for f in sorted((O/'plain/bytecode').glob('*.qbc')):
 assert f.read_bytes()==(O/'tos/bytecode'/f.name).read_bytes()==(O/'c/bytecode'/f.name).read_bytes(),f.name
(O/'bytecode-manifest.json').write_text(json.dumps(rows,indent=2)+'\n');print('21 V7 files identical across all three modes',flush=True)
