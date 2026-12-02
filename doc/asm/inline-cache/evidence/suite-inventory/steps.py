from pathlib import Path
import subprocess
O=Path('.obj-ic-suite-inventory')
for name in ('build','calibrate','fixed-build','run'):
 print('BEGIN',name,flush=True)
 with (O/(name+'.log')).open('w') as log:subprocess.run(['python3',str(O/(name+'.py'))],check=True,stdout=log,stderr=subprocess.STDOUT)
 print('END',name,flush=True)
