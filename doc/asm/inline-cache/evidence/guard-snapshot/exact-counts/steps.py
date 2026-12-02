from pathlib import Path
import subprocess
O=Path('.obj-ic-guard-snapshot-counts')
for name in ['build','calibrate','fixed-build','run','summarize']:
 print('BEGIN',name,flush=True)
 with (O/(name+'.log')).open('w') as log:subprocess.run(['python3',str(O/(name+'.py'))],stdout=log,stderr=subprocess.STDOUT,check=True)
 print('END',name,flush=True)
