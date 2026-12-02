from pathlib import Path
import subprocess
O=Path('.obj-probe-guard')
for script,log in [('build.py','build.log'),('prepare-validation.py','validate.log')]:
 with (O/log).open('w') as f:subprocess.run(['python3',str(O/script)],stdout=f,stderr=subprocess.STDOUT,check=True)
 print(script,'PASS',flush=True)
