from pathlib import Path
import subprocess
O=Path('.obj-elements-outline')
with (O/'compiler.log').open('w') as log:
 subprocess.run(['python3','-m','unittest','discover','-s','tools/asmgen','-p','test_*.py'],stdout=log,stderr=subprocess.STDOUT,check=True)
print('COMPILER SUITE PASS',flush=True)
for script,log in [('build.py','build.log'),('prepare-validation.py','validate.log')]:
 with (O/log).open('w') as f:subprocess.run(['python3',str(O/script)],stdout=f,stderr=subprocess.STDOUT,check=True)
 print(script,'PASS',flush=True)
