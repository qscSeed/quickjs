from pathlib import Path
import subprocess,json,hashlib
R=Path.cwd();O=R/'.obj-ic-vector'
for m in ['plain','tos']:
 d=O/m
 p=subprocess.run(['python3','tools/asm-coverage.py','--generated-dir',str(d/'gen'),'--object',str(d/'quickjs-asm-aarch64.o'),'--handler-object',str(d/'gen/handlers.o'),'--native-object',str(d/'quickjs.o'),'--json'],capture_output=True,text=True,check=True)
 (d/'coverage.json').write_text(p.stdout);print(m,'full coverage/object audit passed')
v=json.loads((O/'validation.json').read_text())
for group in ['source_sha256','artifacts']:
 for path,h in v[group].items():assert hashlib.sha256((R/path).read_bytes()).hexdigest()==h,path
manifest=json.loads((O/'bytecode-manifest.json').read_text());old=R.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode'
for file,rec in manifest.items():
 assert hashlib.sha256((old/file).read_bytes()).hexdigest()==rec['old_sha256'],file
 for m in ['plain','tos']:assert hashlib.sha256((O/m/'bytecode'/file).read_bytes()).hexdigest()==rec['new_sha256'],(m,file)
v['artifacts'][str((O/'c/run-test262').relative_to(R))]=hashlib.sha256((O/'c/run-test262').read_bytes()).hexdigest()
v['stage']='compile-time feedback operands; correctness and three-way performance measured; acceptance pending'
v['repl_pty_validation']={'plain':'banner loaded; 1+2 -> 3; \\q exits 0','tos':'banner loaded; 1+2 -> 3; \\q exits 0'}
(O/'validation.json').write_text(json.dumps(v,indent=2)+'\n');print('FINAL HASH AND VALIDATION CHECKS PASSED')
