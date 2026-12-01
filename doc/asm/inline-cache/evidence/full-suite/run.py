from pathlib import Path
import subprocess
O=Path.cwd()/'.obj-ic-acceptance-20261201'
for name in ['octane','test262']:
 subprocess.run(['python3','-u',str(O/(name+'.py'))],check=True)
