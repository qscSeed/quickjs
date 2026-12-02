from pathlib import Path
import subprocess,json,hashlib
R=Path.cwd();O=R/'.obj-ic-guard-snapshot';base=R/'.obj-ic-vector/plain/bytecode';rows=[]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for mode in ['plain','tos']:
 dest=O/mode/'bytecode';dest.mkdir(exist_ok=True)
 command=[str(O/mode/'octane'),'--compile',str(R.parent/'quickjs-ic-bench/octane'),str(dest)]
 run=subprocess.run(command,capture_output=True,text=True,check=True);(O/(mode+'-bytecode.log')).write_text(run.stdout+run.stderr)
 files=sorted(p.name for p in base.iterdir() if p.is_file());assert len(files)==21
 for name in files:
  assert sha(base/name)==sha(dest/name),name
  rows.append(dict(mode=mode,name=name,sha256=sha(dest/name),byte_identical_to_prefix_and_vector=True))
(O/'bytecode-results.json').write_text(json.dumps(rows,indent=2)+'\n');print('all 21 bytecodes identical in both modes')
