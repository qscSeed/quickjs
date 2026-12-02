from pathlib import Path
import subprocess,hashlib,json
R=Path.cwd();O=R/'.obj-ic-metadata';P=R.parent/'quickjs-llvm-ic';rows=[]
f=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL']
for name,source,lib in [('parent',P/'quickjs.c',P/'.obj-ic-primary-publication/c/libquickjs.a'),('metadata',R/'quickjs.c',O/'c/libquickjs.a')]:
 exe=O/('body-dump-'+name);command=['clang',*f,'-DQJS_ENGINE_SOURCE="'+str(source)+'"',str(O/'body-dump.c'),str(lib),'-lm','-lpthread','-ldl','-o',str(exe)];subprocess.run(command,check=True)
 data=subprocess.check_output([str(exe),str(R.parent/'quickjs-ic-bench/octane')]);(O/('bodies-'+name+'.bin')).write_bytes(data);rows.append(dict(variant=name,command=command,bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
 print(name,len(data),rows[-1]['sha256'],flush=True)
assert (O/'bodies-parent.bin').read_bytes()==(O/'bodies-metadata.bin').read_bytes()
(O/'body-equivalence.json').write_text(json.dumps(dict(scope='All original 21 sources; recursively compare real compiler instruction bodies, scalar frame sizes and constant-pool tag structure; native atom numbers normalized to exact UTF-8 names; immutable slot metadata excluded from comparison',same=True,samples=rows),indent=2)+'\n');print('BODY EQUIVALENCE PASS',flush=True)
