from pathlib import Path
import subprocess,sys
m=sys.argv[1];d=Path('.obj-ic-own-kind')/m;d.mkdir(exist_ok=True)
f=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL']
if m!='c':f+=['-DCONFIG_ASM_AARCH64']
subprocess.run(['clang',*f,'tests/test_ic_own_class.c',f'.obj-ic-prefix/{m}/libquickjs.a','-lm','-lpthread','-ldl','-o',str(d/'test-own-parent')],check=True)
r=subprocess.run([d/'test-own-parent'],capture_output=True,text=True);(d/'parent-fixture.log').write_text(r.stdout+r.stderr);print(m,r.returncode,r.stdout,r.stderr)
assert (r.returncode==0) if m=='c' else (r.returncode!=0)
