from pathlib import Path
import subprocess
O=Path('.obj-ic-decoder-counts')
for name in ('fixed-build','run'):
 with (O/(name+'.log')).open('w') as log:subprocess.run(['python3',str(O/(name+'.py'))],check=True,stdout=log,stderr=subprocess.STDOUT)
 print('PASS',name,flush=True)
