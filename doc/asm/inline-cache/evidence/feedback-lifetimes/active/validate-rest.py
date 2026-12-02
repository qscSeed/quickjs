from pathlib import Path
import subprocess
O=Path('.obj-active-guard')
for n in ['validate.py','asan.py']:
 subprocess.run(['python3',str(O/n)],check=True)
