from pathlib import Path
import subprocess
O=Path('.obj-ic-hot-primary-counts')
for name in ('build','calibrate'):
 with (O/(name+'.log')).open('w') as log:subprocess.run(['python3',str(O/(name+'.py'))],stdout=log,stderr=subprocess.STDOUT,check=True)
 print('PASS',name,flush=True)
