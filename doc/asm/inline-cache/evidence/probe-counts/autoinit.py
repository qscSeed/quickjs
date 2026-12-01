from pathlib import Path
import subprocess
O=Path('.obj-ic-probe-counts')
for mode in ['plain','tos']:
 flags=['-O2','-g','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']
 if mode=='tos':flags+=['-DCONFIG_ASM_TOS_CACHE']
 exe=O/mode/'autoinit-proof'
 subprocess.run(['clang',*flags,str(O/'autoinit.c'),f'.obj-ic-prefix/{mode}/libquickjs.a','-lm','-lpthread','-ldl','-o',str(exe)],check=True)
 r=subprocess.run([exe],capture_output=True,text=True);(O/mode/'autoinit.log').write_text(r.stdout+r.stderr);print(mode,r.returncode,r.stdout,r.stderr,flush=True);assert r.returncode==0
