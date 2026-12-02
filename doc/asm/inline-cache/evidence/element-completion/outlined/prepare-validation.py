from pathlib import Path
import subprocess
R=Path.cwd();O=R/'.obj-elements-outline';S=R.parent/'quickjs-llvm-ic-sparse/.obj-sparse';K=R.parent/'quickjs-llvm-ic-keyed-bridge/.obj-keyed-bridge';P=R.parent/'quickjs-llvm-ic'
for n in ['validate.py','asan.py']:
 s=(S/n).read_text().replace(".obj-sparse",".obj-elements-outline");(O/n).write_text(s)
# Plain C fixture uses the unchanged frozen C-interpreter archive.
D=O/'c';D.mkdir(exist_ok=True)
flags=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL']
subprocess.run(['clang',*flags,'tests/test_asm_sparse.c',str(K/'c/libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(D/'test_asm_sparse')],check=True);subprocess.run([str(D/'test_asm_sparse')],check=True)
D=O/'micro';D.mkdir(exist_ok=True)
for name,lib in [('pre_sparse',K/'tos/libquickjs.a'),('parent',S/'tos/libquickjs.a'),('current',O/'tos/libquickjs.a')]:
 subprocess.run(['clang','-O2','-g','-Wall','-Werror','-I.',str(O/'dense-work.c'),str(lib),'-lm','-lpthread','-ldl','-o',str(D/name)],check=True)
# Hardware phase driver has no semantic/C diagnostic counters.
D=O/'phase';D.mkdir(exist_ok=True)
subprocess.run(['clang','-O2','-c',str(K/'phase-counters.c'),'-o',str(D/'counters.o')],check=True)
for name,lib in [('pre_sparse',K/'tos/libquickjs.a'),('parent',S/'tos/libquickjs.a'),('current',O/'tos/libquickjs.a')]:
 subprocess.run(['clang',str(P/'.obj-ic-shape-work/fixed-driver.o'),str(D/'counters.o'),str(lib),'-lm','-lpthread','-ldl','-o',str(D/name)],check=True)
for n in ['validate.py','asan.py']:
 subprocess.run(['python3',str(O/n)],check=True)
