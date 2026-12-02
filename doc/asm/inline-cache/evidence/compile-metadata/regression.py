from pathlib import Path
import subprocess,sys
R=Path.cwd();O=R/'.obj-ic-metadata';mode=sys.argv[1]
flags=['-O2', '-g', '-Wall', '-Werror', '-I.', '-fwrapv', '-funsigned-char', '-D_GNU_SOURCE', '-DCONFIG_VERSION="2026-06-04"', '-DCONFIG_TEMPORAL_INTL']
if mode!='c':flags+=['-DCONFIG_ASM_AARCH64']
if mode=='tos':flags+=['-DCONFIG_ASM_TOS_CACHE']
tests=['test_ic_metadata','test_ic_decode','test_ic_autoinit','test_ic_own_class','test_ic_keyed','test_ic_cpool','test_ic_feedback','test_ic_bytecode','test_ic_transitions']
if mode!='c':tests+=['test_ic_initial','test_ic_named','test_ic_megamorphic','test_ic_prototypes','test_asm_getters','test_asm_refcount','test_asm_raw']
if len(sys.argv)>2:tests=sys.argv[2:]
for test in tests:
 print('BEGIN',mode,test,flush=True)
 subprocess.run(['clang',*flags,'tests/'+test+'.c',str(O/mode/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(O/mode/test)],check=True)
 subprocess.run([O/mode/test],check=True)
