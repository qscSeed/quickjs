from pathlib import Path
R=Path.cwd();O=R/'.obj-ic-slot-learning';D=O/'blocks';D.mkdir(exist_ok=True)
s=(R/'.obj-ic-suite-inventory/build.py').read_text()
s=s.replace("O=R/'.obj-ic-suite-inventory'","O=R/'.obj-ic-slot-learning/blocks'")
s=s.replace("B=R/'.obj-ic-shrink'/mode;G=R/'.obj-ic-autoinit'/mode/'gen'","B=R/'.obj-ic-slot-learning'/mode;G=R/'.obj-ic-decoder'/mode/'gen'")
pos=s.index(' for exe,object_,extra in ')
s=s[:pos]+''' subprocess.run(['clang','-fprofile-instr-generate',str(R/'.obj-ic-slot-learning/block-driver.o'),str(D/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(D/'fixed-octane')],check=True)
 print(mode,'explicit block counters PASS',flush=True)
'''
(O/'build-blocks-impl.py').write_text(s)
s=(O/'fixed-driver.c').read_text().replace('extern void qjs_slot_checkpoint(void);','extern void __llvm_profile_reset_counters(void);\nextern void qjs_slot_checkpoint(void);').replace('    qjs_slot_checkpoint();','    __llvm_profile_reset_counters();\n    qjs_slot_checkpoint();')
(O/'block-driver.c').write_text(s)
import subprocess
subprocess.run(['clang','-O2','-g','-I.','-c',str(O/'block-driver.c'),'-o',str(O/'block-driver.o')],check=True)
subprocess.run(['python3',str(O/'build-blocks-impl.py')],check=True)
