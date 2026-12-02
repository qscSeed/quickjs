from pathlib import Path
import subprocess
O=Path('.obj-ic-decoder')
def run(name):
 with (O/(name+'.log')).open('w') as log:subprocess.run(['python3',str(O/(name+'.py'))],check=True,stdout=log,stderr=subprocess.STDOUT)
 print('PASS',name,flush=True)
for name in ('bytecode','asan','pgo-smoke','validate'):run(name)
print('ALL CHECKS PASS',flush=True)
