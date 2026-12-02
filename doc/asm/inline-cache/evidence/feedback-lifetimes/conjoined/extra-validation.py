from pathlib import Path
import subprocess
R=Path.cwd();O=R/'.obj-probe-guard'
for mode in ['plain','tos']:
 flags=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']+(['-DCONFIG_ASM_TOS_CACHE'] if mode=='tos' else [])
 exe=O/mode/'test_ic_cpool';subprocess.run(['clang',*flags,'tests/test_ic_cpool.c',str(O/mode/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(exe)],check=True);subprocess.run([str(exe)],check=True)
subprocess.run(['python3',str(O/'prepare-phase.py')],check=True)
