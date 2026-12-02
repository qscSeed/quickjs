from pathlib import Path
import subprocess
R=Path.cwd();O=R/'.obj-ic-metadata';P=R.parent/'quickjs-llvm-ic';B=R.parent/'quickjs-llvm-builtins/.obj-validation-20261201'
for mode in ('plain','tos','c'):
 D=O/mode
 for exe,obj,extras in [('qjs',P/'.obj-ic-keyed'/mode/'qjs.o',[P/'.obj-ic-vector/plain/repl.o']),('octane',P/'.obj-ic-vector/octane-bytecode.o',[]),('run-test262',B/'run-test262.o',[])]:
  subprocess.run(['clang','-rdynamic',str(obj),*map(str,extras),str(D/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(D/exe)],check=True)
s=(P/'.obj-ic-primary-publication/validate.py').read_text().replace("out=root/'.obj-ic-primary-publication'","out=root/'.obj-ic-metadata'");(O/'validate.py').write_text(s)
subprocess.run(['python3',str(O/'validate.py')],check=True)
