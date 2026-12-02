from pathlib import Path
import subprocess
O=Path('.obj-ic-primary-publication')
remaining=['test_ic_decode','test_ic_autoinit','test_ic_own_class','test_ic_cpool','test_ic_bytecode','test_ic_initial','test_ic_megamorphic','test_asm_getters','test_asm_refcount','test_asm_raw']
for mode in ('plain','tos'):
 with (O/('remaining-'+mode+'-final.log')).open('w') as f:subprocess.run(['python3',str(O/'regression.py'),mode,*remaining],check=True,stdout=f,stderr=subprocess.STDOUT)
 print(mode,'REMAINING DIRECTED PASS',flush=True)
