from pathlib import Path
import subprocess
R=Path.cwd();D=R/'.obj-ic-normalize/diagnostic'
for mode in ['plain','tos']:
 for version,lib in [('old',R/'.obj-ic-normalize/width'/mode/'libquickjs.a'),('new',R/'.obj-ic-normalize/names'/mode/'libquickjs.a')]:
  flags=['-O2','-g','-Wall','-Werror','-I'+str(D/version),'-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']
  if mode=='tos':flags+=['-DCONFIG_ASM_TOS_CACHE']
  out=D/(mode+'-'+version)
  subprocess.run(['clang',*flags,D/'probe.c',lib,'-lm','-lpthread','-ldl','-o',out],check=True)
  with (D/(mode+'-'+version+'.log')).open('w') as f:subprocess.run([out,D/'workload.js'],check=True,stdout=f)
  print(mode,version,'PASS',flush=True)
