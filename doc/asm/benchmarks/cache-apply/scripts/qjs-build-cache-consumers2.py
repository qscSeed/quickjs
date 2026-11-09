from pathlib import Path
import subprocess,shutil,json,hashlib,struct,os,concurrent.futures,re
root=Path('/Users/wangyimin/workspace/meituan/quickjs');d=root.parent/'quickjs-ic-bench/arm64-cache-consumers2-20261109';prev=root.parent/'quickjs-ic-bench/arm64-numeric-paths-20261109/truthy-inline'
files=list(root.glob('quickjs*.[ch]'))+list(root.glob('quickjs*.inc'))+list(root.glob('quickjs*.S'))+[root/'Makefile',root/'tests/test_asm_raw.c',root/'tests/test_asm_refcount.c',root/'tests/test_asm_indexed_paths.js'];manifest={}
for p in files:
 rel=p.relative_to(root);dst=d/'source'/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst);manifest[str(rel)]=hashlib.sha256(p.read_bytes()).hexdigest()
(d/'source-sha256.json').write_text(json.dumps(manifest,indent=2)+'\n')
def textsection(path):
 data=path.read_bytes();pos=32
 for _ in range(struct.unpack_from('<I',data,16)[0]):
  cmd,size=struct.unpack_from('<II',data,pos)
  if cmd==0x19:
   for i in range(struct.unpack_from('<I',data,pos+64)[0]):
    a=pos+72+i*80
    if data[a:a+16].split(b'\0')[0]==b'__text':
     size=struct.unpack_from('<Q',data,a+40)[0];off=struct.unpack_from('<I',data,a+48)[0];return data[off:off+size]
  pos+=size
 raise RuntimeError('missing text')
text=None;symbols=None
for name in ['base','lnot','stor','both']:
 v=d/name;v.mkdir(exist_ok=True);s=(root/'quickjs-asm-tos.S.inc').read_text()
 for mode,handler in [('lnot','lnot'),('stor','put_array_el')]:
  if name not in [mode,'both']:
   old=f'    .quad Lcache_{handler}\n';assert s.count(old)==1;s=s.replace(old,f'    .quad Lcache_spill_{handler}\n')
 (v/'tos.S.inc').write_text(s);entry=(root/'quickjs-asm-aarch64.S').read_text().replace('#include "quickjs-asm-tos.S.inc"',f'#include "{v}/tos.S.inc"');(v/'entry.S').write_text(entry);obj=v/'quickjs-asm-aarch64.o'
 subprocess.run(['clang','-g','-I'+str(root),'-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE','-c',str(v/'entry.S'),'-o',str(obj)],check=True);lib=v/'libquickjs.a';shutil.copy2(root/'libquickjs.a',lib);subprocess.run(['ar','rcs',str(lib),str(obj)],check=True)
 for src,label in [(root/'tools/octane-bytecode.c','octane'),(root/'tools/octane-suite.c','suite'),(root.parent/'quickjs-ic-bench/arm64-cached-fields-20261109/property-focus.c','focus')]:subprocess.run(['clang','-O2','-g',str(src),str(lib),'-lm','-lpthread','-ldl','-o',str(d/f'bin/{label}-{name}')],check=True)
 raw=textsection(obj);sym=subprocess.check_output(['nm','-n',str(d/f'bin/octane-{name}')],text=True);(v/'symbols.txt').write_text(sym)
 if text is None:text=raw;symbols=sym
 else:assert raw==text and sym==symbols,'control code/addresses differ'
 with (v/'internal-validation.log').open('w') as f:
  for test in ['test_asm_js_calls','test_asm_raw','test_asm_refcount','test_asm_interrupt']:
   exe=v/test;subprocess.run(['clang','-g',str(root/'.obj-arm64/tests'/(test+'.o')),str(lib),'-lm','-lpthread','-ldl','-o',str(exe)],check=True);p=subprocess.run([str(exe)],capture_output=True,text=True,timeout=120);f.write(p.stdout+p.stderr);assert p.returncode==0,(name,test,p.stderr)
assert text==textsection(root/'.obj-arm64/quickjs-asm-aarch64.o')
# Every pre-existing assembly instruction is unchanged; only table pointers switch.
a=subprocess.run(['ar','p',str(d/'baseline/libquickjs.a'),'quickjs-asm-aarch64.o'],capture_output=True,check=True).stdout;(d/'baseline/assembly.o').write_bytes(a);oldtext=textsection(d/'baseline/assembly.o');assert text[:len(oldtext)]==oldtext
(d/'layout-identity.json').write_text(json.dumps({'previous_text_bytes':len(oldtext),'new_text_bytes':len(text),'all_prior_text_identical':True,'control_text_identical':True,'control_linked_symbols_identical':True,'production_matches_both':True},indent=2)+'\n')
for label,lib in [('prev',d/'baseline/libquickjs.a'),('befr',root.parent/'quickjs-ic-bench/arm64-gap-validation-20261108/base/libquickjs.a')]:
 for src,mode in [(root/'tools/octane-bytecode.c','octane'),(root/'tools/octane-suite.c','suite'),(root.parent/'quickjs-ic-bench/arm64-cached-fields-20261109/property-focus.c','focus')]:subprocess.run(['clang','-O2','-g',str(src),str(lib),'-lm','-lpthread','-ldl','-o',str(d/f'bin/{mode}-{label}')],check=True)
for mode in ['suite','focus']:shutil.copy2(prev/f'bin/{mode}-c',d/f'bin/{mode}-c___')
shutil.copy2(root.parent/'quickjs-ic-bench/arm64-original-bytecode-20261108/bin/octane-c',d/'bin/octane-c___')
# Reuse the proven instrumented C core only after checking its source identity.
old=json.loads((prev/'source-sha256.json').read_text());common=[n for n in old if n.startswith('quickjs') and not n.endswith(('.S','.S.inc'))];assert all(old[n]==manifest[n] for n in common)
v=d/'sanitize';v.mkdir(exist_ok=True);lib=v/'libquickjs.a';shutil.copy2(prev/'sanitize/libquickjs.a',lib);subprocess.run(['ar','rcs',str(lib),str(root/'.obj-arm64/quickjs-asm-aarch64.o')],check=True)
flags=['-O2','-g','-funsigned-char','-fwrapv','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE','-fsanitize=address,undefined','-fno-omit-frame-pointer']
def compile_test(name):subprocess.run(['clang',*flags,'-c',str(root/f'tests/{name}.c'),'-o',str(v/(name+'.o'))],check=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(compile_test,['test_asm_raw','test_asm_refcount']))
link=['-g','-fsanitize=address,undefined','-fno-omit-frame-pointer'];subprocess.run(['clang',*link,str(root/'.obj-arm64-sanitize/qjs.o'),str(root/'.obj-arm64-sanitize/repl.o'),str(lib),'-lm','-lpthread','-ldl','-o',str(v/'qjs')],check=True)
for test in ['test_asm_js_calls','test_asm_raw','test_asm_refcount','test_asm_interrupt']:
 obj=(v if test in ['test_asm_raw','test_asm_refcount'] else prev.parent/'indexed/sanitize')/(test+'.o');subprocess.run(['clang',*link,str(obj),str(lib),'-lm','-lpthread','-ldl','-o',str(v/test)],check=True)
(d/'sanitize/core-identity.json').write_text(json.dumps({n:manifest[n] for n in common},indent=2)+'\n');checks=[];commands=[r['command'] for r in json.loads((prev/'validation.json').read_text()) if r['mode']=='release']
for mode in ['release','sanitize']:
 with (d/(mode+'-validation.log')).open('w') as log:
  for cmd in commands:
   if mode=='sanitize':cmd=[str(v/Path(cmd[0]).name),*cmd[1:]]
   p=subprocess.run(cmd,cwd=root,capture_output=True,text=True,env={**os.environ,'TZ':'UTC','ASAN_OPTIONS':'detect_leaks=0:halt_on_error=1','UBSAN_OPTIONS':'halt_on_error=1:print_stacktrace=1'},timeout=120);log.write(repr(cmd)+'\n'+p.stdout+p.stderr);log.flush();checks.append({'mode':mode,'command':cmd,'returncode':p.returncode});assert p.returncode==0,(cmd,p.stdout,p.stderr)
(d/'validation.json').write_text(json.dumps(checks,indent=2)+'\n');print('All four matched controls and 23 release + 23 C-core ASan/UBSan suites passed; exact old text prefix retained',flush=True)
