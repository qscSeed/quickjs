from pathlib import Path
import subprocess,json
O=Path('.obj-ic-hot-primary')
def run(args,name):
 with (O/name).open('w') as log:subprocess.run(list(map(str,args)),check=True,stdout=log,stderr=subprocess.STDOUT)
 print('PASS',name,flush=True)
run(['python3',O/'build.py','plain','tos'],'build-final.log')
run(['python3','-m','unittest','discover','-s','tools/asmgen','-p','test_*.py'],'generator-labelled.log')
for mode in ('plain','tos','c'):
 run(['python3',O/'regression.py',mode,'test_ic_primary','test_ic_named','test_ic_feedback','test_ic_bytecode'],'labelled-'+mode+'.log')
run(['python3',O/'bytecode.py'],'bytecode-final.log')
run(['python3',O/'asan.py'],'asan.log')
run(['python3',O/'pgo-smoke.py'],'pgo-smoke.log')
run(['python3',O/'validate.py'],'test262-run.log')
print('ALL CHECKS PASS',flush=True)
