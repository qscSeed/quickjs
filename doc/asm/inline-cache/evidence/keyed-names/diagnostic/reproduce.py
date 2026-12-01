from pathlib import Path
import subprocess
R=Path.cwd();D=R/'.obj-ic-normalize/diagnostic';D.mkdir(parents=True,exist_ok=True)
for version in ['old','new']:
 (D/version).mkdir(exist_ok=True)
 for name in ['quickjs.c','quickjs-ic-runtime.inc']:
  data=subprocess.check_output(['git','show','6f15f71:'+name]) if version=='old' else (R/name).read_bytes()
  (D/version/name).write_bytes(data)
subprocess.run(['python3',str(D/'build.py')],check=True)
