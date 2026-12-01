import subprocess
from pathlib import Path
import subprocess,sys
ROOT=Path(subprocess.check_output(['git','rev-parse','--show-toplevel'],text=True).strip())
for mode in ['plain','tos']:
 out=ROOT/'.obj-validation-fixed'/mode
 flags=['-O2','-g','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']
 if mode=='tos':flags+=['-DCONFIG_ASM_TOS_CACHE']
 for t in ['test_asm_getters','test_asm_proto_lookup','test_asm_js_calls','test_asm_refcount']:
  cmd=['clang',*flags,'tests/'+t+'.c',str(out/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(out/(t+'-c'))]
  subprocess.run(cmd,cwd=ROOT,check=True);subprocess.run([str(out/(t+'-c'))],cwd=ROOT,check=True)
  print('PASS',mode,t,flush=True)
