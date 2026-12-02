from pathlib import Path
import shutil,subprocess,json,hashlib
R=Path.cwd();O=R/'.obj-cache-cause';M=R.parent/'quickjs-llvm-ic-metadata/.obj-ic-metadata';W=M.parent
for name in ['keyed-bypass']:
 D=O/name;S=D/'source';S.mkdir(parents=True,exist_ok=True)
 for p in W.iterdir():
  if p.is_file() and p.suffix in ['.c','.h','.inc']:shutil.copy2(p,S/p.name)
 shutil.copytree(W/'tools/asmgen',S/'tools/asmgen',dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__'))
 if name=='keyed-bypass':
  for file in ['operations.py','heap_ir.py']:
   p=S/'tools/asmgen'/file;t=p.read_text();a="g.at(keyed_entry).end('keyed_start')";assert t.count(a)==1
   b="g.at(keyed_entry).slow()" if file=='operations.py' else "g.at(keyed_entry).end('service',*arguments(g,plan,decoded))"
   p.write_text(t.replace(a,b))
  p=S/'quickjs-asm-properties-runtime.inc';t=p.read_text();old=subprocess.check_output(['git','show','68a1166:quickjs-asm-properties-runtime.inc'],text=True)
  for signature in ['JSValue js_asm_rt_get_key(', 'int js_asm_rt_set_key(']:
   a=old.index(signature);b=old.index('\n}',a)+2;i=t.index(signature);j=t.index('\n}',i)+2;t=t[:i]+old[a:b]+t[j:]
  p.write_text(t)
 with (D/'build.log').open('w') as log:
  def run(c):print('RUN',*map(str,c),file=log,flush=True);subprocess.run(list(map(str,c)),cwd=S,stdout=log,stderr=subprocess.STDOUT,check=True)
  run(['python3',S/'tools/asmgen/generate.py','--check','--output-dir',D/'gen','--tos'])
  shutil.copy2(M/'tos/libquickjs.a',D/'libquickjs.a');run(['ar','r',D/'libquickjs.a',D/'gen/handlers.o'])
  flags=['-O2','-g','-Wall','-Werror','-I'+str(S),'-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE']
  if name in ['store-bypass','keyed-bypass']:
   run(['clang',*flags,'-c',S/'quickjs.c','-o',D/'quickjs.o']);run(['ar','r',D/'libquickjs.a',D/'quickjs.o'])
  (S/'tests').mkdir(exist_ok=True)
  for p in (R/'tests').iterdir():
   if p.is_file() and p.suffix in ['.c','.h']:shutil.copy2(p,S/'tests'/p.name)
  for t in ['test_asm_raw','test_asm_refcount']:
   run(['clang',*flags,S/'tests'/(t+'.c'),D/'libquickjs.a','-lm','-lpthread','-ldl','-o',D/t]);run([D/t])
 (D/'manifest.json').write_text(json.dumps(dict(control=name,scope='diagnostic only; cached ABI; no production runtime switch',runtime_commit='af66ace',source_sha256={str(p.relative_to(S)):hashlib.sha256(p.read_bytes()).hexdigest() for p in S.rglob('*') if p.is_file() and (p.suffix in ['.c','.h','.inc','.py'] or p.name=='contract.json')},library_sha256=hashlib.sha256((D/'libquickjs.a').read_bytes()).hexdigest()),indent=2)+'\n');print(name,'BUILD / AUDIT / RAW / OWNERSHIP PASS',flush=True)
