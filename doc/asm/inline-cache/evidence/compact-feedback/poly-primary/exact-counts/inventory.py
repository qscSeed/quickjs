from pathlib import Path
import subprocess
C=Path('.obj-ic-compact-counts')
for name in ('fixed-build','run'):
 with (C/(name+'.log')).open('w') as out:subprocess.run(['python3',str(C/(name+'.py'))],stdout=out,stderr=subprocess.STDOUT,check=True)
 print('PASS',name,flush=True)
