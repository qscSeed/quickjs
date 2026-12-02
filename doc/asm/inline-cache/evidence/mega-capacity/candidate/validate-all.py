from pathlib import Path
import subprocess
O=Path('.obj-capacity')
for name in ['build.py','validate.py','asan.py']:
 subprocess.run(['python3',str(O/name)],check=True)
with (O/'compiler.log').open('w') as f:subprocess.run(['python3','-m','unittest','discover','-s','tools/asmgen','-p','test_*.py'],stdout=f,stderr=subprocess.STDOUT,check=True)
print('MEGA CAPACITY CORRECTNESS PASS',flush=True)
