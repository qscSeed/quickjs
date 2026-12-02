from pathlib import Path
import subprocess
O=Path('.obj-ic-compact')
for name in ('measure','hardware'):
 with (O/(name+'-run.log')).open('w') as log:subprocess.run(['python3',str(O/(name+'.py'))],check=True,stdout=log,stderr=subprocess.STDOUT)
 print('PASS',name,flush=True)
