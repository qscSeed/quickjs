from pathlib import Path
import subprocess,sys
R=Path.cwd();O=R/'.obj-ic-transitions';mode=sys.argv[1];out=O/mode
flags=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']
if mode=='tos':flags+=['-DCONFIG_ASM_TOS_CACHE']
for test in ['test_ic_transitions','test_ic_keyed','test_ic_feedback','test_ic_megamorphic','test_ic_prototypes','test_asm_getters','test_asm_refcount']:
 subprocess.run(['clang',*flags,'tests/'+test+'.c',out/'libquickjs.a','-lm','-lpthread','-ldl','-o',out/test],check=True);subprocess.run([out/test],check=True)
