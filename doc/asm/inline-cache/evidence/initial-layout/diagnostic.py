from pathlib import Path
import subprocess,shutil,json
R=Path.cwd();O=R/'.obj-ic-initial';D=O/'diagnostic';D.mkdir(exist_ok=True)
rows={}
for variant in ['writer','initial']:
 d=D/variant;d.mkdir(exist_ok=True)
 for p in [*R.glob('*.h'),*R.glob('*.inc')]:shutil.copy2(p,d/p.name)
 if variant=='writer':
  for p in [*R.glob('quickjs*.h'),*R.glob('quickjs*.inc'),R/'quickjs.c']:
   q=subprocess.run(['git','show','0ec0e96:'+p.name],capture_output=True)
   if q.returncode==0:(d/p.name).write_bytes(q.stdout)
 else:shutil.copy2(R/'quickjs.c',d/'quickjs.c')
 s=(d/'quickjs-ic-runtime.inc').read_text();pos=s.index('static void js_ic_mega_free(JSRuntime *rt)');s=s[:pos]+(O/'diagnostic-extra.txt').read_text()+'\n'+s[pos:]
 s=s.replace('static void js_ic_mega_free(JSRuntime *rt)\n{\n','static void js_ic_mega_free(JSRuntime *rt)\n{\n    js_ic_diagnostic_dump();\n')
 needle='    js_ic_feedback_record(rt, slot, &handler);\n    js_ic_cell_release(rt, handler.validity);'
 assert s.count(needle)==1
 s=s.replace(needle,'    js_ic_diagnostic(rt,slot,object,atom,store,handler.kind);\n'+needle)
 (d/'quickjs-ic-runtime.inc').write_text(s)
 flags=['-O2','-g','-Wall','-Werror','-I'+str(d),'-I'+str(R),'-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE']
 subprocess.run(['clang',*flags,'-c',str(d/'quickjs.c'),'-o',str(d/'quickjs.o')],check=True)
 shutil.copy2(R/('.obj-ic-writer' if variant=='writer' else '.obj-ic-initial')/'tos/libquickjs.a',d/'libquickjs.a')
 subprocess.run(['ar','r',str(d/'libquickjs.a'),str(d/'quickjs.o')],check=True)
 subprocess.run(['clang',str(R/'.obj-ic-vector/octane-bytecode.o'),str(d/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(d/'octane')],check=True)
 with (d/'raytrace.log').open('w') as f:subprocess.run([str(d/'octane'),'--run',str(R/'.obj-ic-vector/tos/bytecode'),'--suite','RayTrace'],stdout=f,stderr=subprocess.STDOUT,check=True,timeout=180)
 rows[variant]=[json.loads(l[7:]) for l in (d/'raytrace.log').read_text().splitlines() if l.startswith('ICDIAG ')]
 (D/'results.json').write_text(json.dumps(dict(scope='cold C recording only; diagnostic score not used',rows=rows),indent=2)+'\n');print(variant,json.dumps(rows[variant]),flush=True)
