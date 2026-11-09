from pathlib import Path
import subprocess,shutil,json,hashlib
root=Path('/Users/wangyimin/workspace/meituan/quickjs');r=root.parent/'quickjs-ic-bench/arm64-numeric-paths-20261109';d=r/'truthy';d.mkdir(exist_ok=True);(d/'bin').mkdir(exist_ok=True);(d/'source').mkdir(exist_ok=True)
manifest={}
for p in list(root.glob('quickjs*.[ch]'))+list(root.glob('quickjs*.inc'))+list(root.glob('quickjs*.S'))+[root/'Makefile',root/'tests/test_asm_raw.c',root/'tests/test_asm_truthy_paths.js']:
 rel=p.relative_to(root);dst=d/'source'/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst);manifest[str(rel)]=hashlib.sha256(p.read_bytes()).hexdigest()
(d/'source-sha256.json').write_text(json.dumps(manifest,indent=2)+'\n');symbols=None
for name in ['off','on']:
 v=d/name;v.mkdir(exist_ok=True);base=(root/'quickjs-asm-base.S.inc').read_text();arith=(root/'quickjs-asm-arithmetic.S.inc').read_text();cache=(root/'quickjs-asm-tos.S.inc').read_text()
 if name=='off':
  for op in ['if_true','if_false','if_true8','if_false8']:
   old=f'Lbranch_truth_slow_{op}:\n    adr x17, Lbranch_truth_c_{op}';assert base.count(old)==1;base=base.replace(old,f'Lbranch_truth_slow_{op}:\n    b Lbranch_truth_c_{op}')
  old='Larith_slow_lnot:\n    ldp x10, x11, [x21, #-16]';assert arith.count(old)==1;arith=arith.replace(old,'Larith_slow_lnot:\n    b Larith_c_lnot')
  old='    b.hi Lcache_branch_truthy\\@';assert cache.count(old)==1;cache=cache.replace(old,'    b.hi Lcache_miss_\\name')
 for filename,content in [('base.S.inc',base),('arithmetic.S.inc',arith),('tos.S.inc',cache)]: (v/filename).write_text(content)
 entry=(root/'quickjs-asm-aarch64.S').read_text()
 for stem in ['base','arithmetic','tos']:entry=entry.replace(f'#include "quickjs-asm-{stem}.S.inc"',f'#include "{v}/{stem}.S.inc"')
 (v/'entry.S').write_text(entry);obj=v/'quickjs-asm-aarch64.o';subprocess.run(['clang','-g','-I'+str(root),'-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE','-c',str(v/'entry.S'),'-o',str(obj)],check=True);lib=v/'libquickjs.a';shutil.copy2(root/'libquickjs.a',lib);subprocess.run(['ar','rcs',str(lib),str(obj)],check=True)
 for src,label in [(root/'tools/octane-bytecode.c','octane'),(root/'tools/octane-suite.c','suite'),(r.parent/'arm64-cached-fields-20261109/property-focus.c','focus')]:subprocess.run(['clang','-O2','-g',str(src),str(lib),'-lm','-lpthread','-ldl','-o',str(d/f'bin/{label}-{name}')],check=True)
 sym=subprocess.check_output(['nm','-n',str(d/f'bin/octane-{name}')],text=True);(v/'symbols.txt').write_text(sym)
 if symbols is None:symbols=sym
 else:assert sym==symbols,'positions differ'
for label,lib in [('previous',r/'indexed/libquickjs.a'),('before',r.parent/'arm64-gap-validation-20261108/base/libquickjs.a')]:
 for src,mode in [(root/'tools/octane-suite.c','suite'),(r.parent/'arm64-cached-fields-20261109/property-focus.c','focus')]:subprocess.run(['clang','-O2','-g',str(src),str(lib),'-lm','-lpthread','-ldl','-o',str(d/f'bin/{mode}-{label}')],check=True)
for label in ['suite','focus']:shutil.copy2(r/f'bin/{label}-c',d/f'bin/{label}-c')
# New assembly + unchanged already instrumented C core/auxiliary objects.
v=d/'sanitize';v.mkdir(exist_ok=True);lib=v/'libquickjs.a';shutil.copy2(r/'indexed/sanitize/libquickjs.a',lib);subprocess.run(['ar','rcs',str(lib),str(root/'.obj-arm64/quickjs-asm-aarch64.o')],check=True)
flags=['-O2','-g','-funsigned-char','-fwrapv','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE','-fsanitize=address,undefined','-fno-omit-frame-pointer']
subprocess.run(['clang',*flags,'-c','tests/test_asm_raw.c','-o',str(v/'test_asm_raw.o')],cwd=root,check=True)
link=['-g','-fsanitize=address,undefined','-fno-omit-frame-pointer'];subprocess.run(['clang',*link,str(root/'.obj-arm64-sanitize/qjs.o'),str(root/'.obj-arm64-sanitize/repl.o'),str(lib),'-lm','-lpthread','-ldl','-o',str(v/'qjs')],check=True)
for t in ['test_asm_js_calls','test_asm_raw','test_asm_refcount','test_asm_interrupt']:
 obj=v/'test_asm_raw.o' if t=='test_asm_raw' else r/'indexed/sanitize'/(t+'.o');subprocess.run(['clang',*link,str(obj),str(lib),'-lm','-lpthread','-ldl','-o',str(v/t)],check=True)
# Record that all instrumented C inputs other than test source are unchanged.
old=json.loads((r/'indexed/source-sha256.json').read_text());common=[n for n in old if n.startswith('quickjs') and not n.endswith(('.S','.S.inc'))]
assert all(old[n]==manifest[n] for n in common)
(d/'sanitize/reused-core-identity.json').write_text(json.dumps({n:manifest[n] for n in common},indent=2)+'\n')
cmds=[x['command'] for x in json.loads((r/'indexed/validation.json').read_text())['checks'] if x['mode']=='release'];cmds.insert(18,[str(root/'qjs'),'tests/test_asm_truthy_paths.js']);checks=[]
for mode in ['release','sanitize']:
 with (d/(mode+'-validation.log')).open('w') as log:
  for cmd in cmds:
   cmd=[str(v/Path(cmd[0]).name),*cmd[1:]] if mode=='sanitize' else cmd
   p=subprocess.run(cmd,cwd=root,capture_output=True,text=True,env={**__import__('os').environ,'TZ':'UTC','ASAN_OPTIONS':'detect_leaks=0:halt_on_error=1','UBSAN_OPTIONS':'halt_on_error=1:print_stacktrace=1'},timeout=120);log.write(repr(cmd)+'\n'+p.stdout+p.stderr);log.flush();checks.append({'mode':mode,'command':cmd,'returncode':p.returncode});assert p.returncode==0,(cmd,p.stdout,p.stderr)
(d/'validation.json').write_text(json.dumps(checks,indent=2)+'\n');print('Truthy controls share C core and symbol positions; release/ASan+UBSan suites passed')
# Confirm runtime helper counts using instrumented C and the actual new ASM.
exe=d/'diagnostic';subprocess.run(['clang','-O2','-g',str(r.parent/'arm64-cached-fields-20261109/property-focus.c'),str(root/'.obj-arm64/quickjs-asm-aarch64.o'),str(r/'truthy-diagnostic/libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(exe)],check=True)
for case,n,w in [('raytrace',100,5),('regexp',20,2),('navier-stokes',100,5),('box2d',100,5)]:
 path=d/(case+'-counts.txt');p=subprocess.run([str(exe),str(r.parent/'arm64-bytecode-20261108/bytecode'),case,str(n),str(w)],capture_output=True,text=True,env={**__import__('os').environ,'TZ':'UTC','QJS_TRUTHY_DIAG':str(path)},timeout=180);(d/(case+'-diagnostic.log')).write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr;assert not path.read_text(),(case,path.read_text());print(case,'truthy helper calls=0',flush=True)
