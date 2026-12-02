from pathlib import Path
import subprocess
R=Path.cwd();O=R/'.obj-ic-guard-snapshot-counts'
subprocess.run(['clang','-O2','-g','-I.','-c',str(O/'fixed-driver.c'),'-o',str(O/'fixed-driver.o')],check=True)
for mode in ['plain','tos']:
 subprocess.run(['clang','-fprofile-instr-generate',str(O/'fixed-driver.o'),str(O/mode/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(O/mode/'fixed-octane')],check=True)
