from pathlib import Path
import subprocess
R=Path.cwd();O=R/'.obj-probe-guard';S=R.parent/'quickjs-llvm-ic-sparse/.obj-sparse';K=R.parent/'quickjs-llvm-ic-keyed-bridge/.obj-keyed-bridge';P=R.parent/'quickjs-llvm-ic'
for n in ['validate.py','asan.py']:
 s=(S/n).read_text().replace(".obj-sparse",".obj-probe-guard").replace('test_asm_sparse','test_ic_decode');(O/n).write_text(s)
for n in ['validate.py','asan.py']:
 subprocess.run(['python3',str(O/n)],check=True)
