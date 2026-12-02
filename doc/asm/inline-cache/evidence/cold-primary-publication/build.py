from pathlib import Path
import subprocess,shutil,json,hashlib
R=Path.cwd();O=R/'.obj-ic-primary-publication';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();rows=[]
for mode in ('plain','tos'):
 D=O/mode;D.mkdir(exist_ok=True);B=R/'.obj-ic-decoder'/mode
 flags=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']
 if mode=='tos':flags+=['-DCONFIG_ASM_TOS_CACHE']
 subprocess.run(['clang',*flags,'-c','quickjs.c','-o',str(D/'quickjs.o')],check=True)
 shutil.copy2(B/'libquickjs.a',D/'libquickjs.a');subprocess.run(['ar','r',str(D/'libquickjs.a'),str(D/'quickjs.o')],check=True)
 for exe,obj,extra in [('qjs',R/'.obj-ic-keyed'/mode/'qjs.o',[R/'.obj-ic-vector/plain/repl.o']),('octane',R/'.obj-ic-vector/octane-bytecode.o',[])]:
  subprocess.run(['clang','-rdynamic',str(obj),*map(str,extra),str(D/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(D/exe)],check=True)
 rows.append(dict(mode=mode,command=['clang',*flags,'-c','quickjs.c'],core_sha256=sha(D/'quickjs.o'),parent_core_sha256=sha(B/'quickjs.o'),binary_sha256=sha(D/'octane'),handler_object_sha256=sha(B/'gen/handlers.o')));print(mode,'BUILD PASS',flush=True)
(O/'build.json').write_text(json.dumps(rows,indent=2)+'\n')
