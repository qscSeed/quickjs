from pathlib import Path
import subprocess
O=Path('.obj-ic-compact')
def run(args,name):
 with (O/name).open('w') as log:subprocess.run(list(map(str,args)),check=True,stdout=log,stderr=subprocess.STDOUT)
 print('PASS',name,flush=True)
for mode in ('plain','tos','c'):
 run(['python3',O/'regression.py',mode,'test_ic_compact'],'compact-final-'+mode+'.log')
run(['python3',O/'bytecode.py'],'bytecode-final.log')
run(['python3',O/'asan.py'],'asan.log')
run(['python3',O/'pgo-smoke.py'],'pgo-smoke.log')
run(['python3',O/'validate.py'],'test262-run.log')
print('ALL CHECKS PASS',flush=True)
