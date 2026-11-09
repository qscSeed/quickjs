from pathlib import Path
import subprocess,shutil,struct,json,hashlib,os,concurrent.futures
root=Path('/Users/wangyimin/workspace/meituan/quickjs');d=root.parent/'quickjs-ic-bench/arm64-small-apply-20261109';v=d/'source';v.mkdir();manifest={}
for p in list(root.glob('quickjs*.[ch]'))+list(root.glob('quickjs*.inc'))+list(root.glob('quickjs*.S'))+[root/'Makefile',*root.glob('tests/test_asm_*.c'),root/'tests/test_asm_apply_paths.js',root/'tests/test_asm_indexed_paths.js']:
 rel=p.relative_to(root);dst=v/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst);manifest[str(rel)]=hashlib.sha256(p.read_bytes()).hexdigest()
(d/'source-sha256.json').write_text(json.dumps(manifest,indent=2)+'\n')
core=root/'.obj-arm64/quickjs.o';data=bytearray(core.read_bytes());pos=32;text=None
for _ in range(struct.unpack_from('<I',data,16)[0]):
 cmd,size=struct.unpack_from('<II',data,pos)
 if cmd==0x19:
  for i in range(struct.unpack_from('<I',data,pos+64)[0]):
   a=pos+72+i*80
   if data[a:a+16].split(b'\0')[0]==b'__text':text=(struct.unpack_from('<Q',data,a+32)[0],struct.unpack_from('<Q',data,a+40)[0],struct.unpack_from('<I',data,a+48)[0])
 pos+=size
sym=subprocess.check_output(['nm','-n',str(core)],text=True);import re
m=re.search(r'^([0-9a-f]+)\s+t\s+_js_asm_try_small_apply$',sym,re.M);assert m and text;addr=int(m[1],16);off=text[2]+addr-text[0];original=data[off:off+8].hex();data[off:off+8]=struct.pack('<II',0x52800000,0xd65f03c0)
patched=d/'off-quickjs.o';patched.write_bytes(data);assert sum(a!=b for a,b in zip(core.read_bytes(),data))<=8
symbols=None
for name in ['off_','on__']:
 lib=d/(name+'.a');shutil.copy2(root/'libquickjs.a',lib)
 if name=='off_':
  target=d/'off_/quickjs.o';target.parent.mkdir();shutil.copy2(patched,target);subprocess.run(['ar','rcs',str(lib),str(target)],check=True)
 for src,mode in [(root/'tools/octane-bytecode.c','octane'),(root/'tools/octane-suite.c','suite'),(root.parent/'quickjs-ic-bench/arm64-cached-fields-20261109/property-focus.c','focus')]:subprocess.run(['clang','-O2','-g',str(src),str(lib),'-lm','-lpthread','-ldl','-o',str(d/f'bin/{mode}-{name}')],check=True)
 s=subprocess.check_output(['nm','-n',str(d/f'bin/octane-{name}')],text=True);(d/(name+'-symbols.txt')).write_text(s)
 if symbols is None:symbols=s
 else:assert symbols==s,'linked addresses differ'
(d/'control-identity.json').write_text(json.dumps({'common_core_except_two_words':True,'patched_function':'js_asm_try_small_apply','original_entry_bytes':original,'replacement':'mov w0,#0; ret','linked_symbols_identical':True},indent=2)+'\n')
for mode in ['focus','suite']:
 shutil.copy2(root.parent/f'quickjs-ic-bench/arm64-cache-consumers2-20261109/bin/{mode}-c___',d/f'bin/{mode}-c___');shutil.copy2(root.parent/f'quickjs-ic-bench/arm64-cache-consumers2-20261109/bin/{mode}-befr',d/f'bin/{mode}-befr')
 for label,lib in [('prev',d/'baseline/libquickjs.a')]:subprocess.run(['clang','-O2','-g',str(root/'tools/octane-suite.c' if mode=='suite' else root.parent/'quickjs-ic-bench/arm64-cached-fields-20261109/property-focus.c'),str(lib),'-lm','-lpthread','-ldl','-o',str(d/f'bin/{mode}-{label}')],check=True)
shutil.copy2(root.parent/'quickjs-ic-bench/arm64-cache-consumers2-20261109/bin/octane-c___',d/'bin/octane-c___');shutil.copy2(root.parent/'quickjs-ic-bench/arm64-cache-consumers2-20261109/bin/octane-befr',d/'bin/octane-befr')
v=d/'sanitize';v.mkdir();flags=['-O2','-g','-funsigned-char','-fwrapv','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE','-fsanitize=address,undefined','-fno-omit-frame-pointer'];tests=['test_asm_js_calls','test_asm_raw','test_asm_refcount','test_asm_interrupt'];jobs=[('quickjs.c','quickjs')]+[(f'tests/{t}.c',t) for t in tests]
def compile(job):
 src,name=job;subprocess.run(['clang',*flags,'-c',str(root/src),'-o',str(v/(name+'.o'))],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(compile,jobs))
objects=[]
for member in subprocess.check_output(['ar','t',str(root/'libquickjs.a')],text=True).splitlines():
 if member.startswith('__.SYMDEF'):continue
 name=Path(member).name
 if name=='quickjs.o':objects.append(str(v/name));continue
 if name=='quickjs-asm-aarch64.o':objects.append(str(root/'.obj-arm64'/name));continue
 matches=list((root/'.obj-arm64-sanitize').rglob(name));assert len(matches)==1;objects.append(str(matches[0]))
lib=v/'libquickjs.a';subprocess.run(['ar','rcs',str(lib),*objects],check=True);link=['-g','-fsanitize=address,undefined','-fno-omit-frame-pointer'];subprocess.run(['clang',*link,str(root/'.obj-arm64-sanitize/qjs.o'),str(root/'.obj-arm64-sanitize/repl.o'),str(lib),'-lm','-lpthread','-ldl','-o',str(v/'qjs')],check=True)
for t in tests:subprocess.run(['clang',*link,str(v/(t+'.o')),str(lib),'-lm','-lpthread','-ldl','-o',str(v/t)],check=True)
previous=root.parent/'quickjs-ic-bench/arm64-cache-consumers2-20261109/validation.json';commands=[r['command'] for r in json.loads(previous.read_text()) if r['mode']=='release'];commands.insert(19,[str(root/'qjs'),'tests/test_asm_apply_paths.js']);checks=[]
for mode in ['release','sanitize']:
 with (d/(mode+'-validation.log')).open('w') as log:
  for cmd in commands:
   if mode=='sanitize':cmd=[str(v/Path(cmd[0]).name),*cmd[1:]]
   p=subprocess.run(cmd,cwd=root,capture_output=True,text=True,env={**os.environ,'TZ':'UTC','ASAN_OPTIONS':'detect_leaks=0:halt_on_error=1','UBSAN_OPTIONS':'halt_on_error=1:print_stacktrace=1'},timeout=120);log.write(repr(cmd)+'\n'+p.stdout+p.stderr);log.flush();checks.append({'mode':mode,'command':cmd,'returncode':p.returncode});assert p.returncode==0,(cmd,p.stdout,p.stderr)
(d/'validation.json').write_text(json.dumps(checks,indent=2)+'\n');print('Small apply: two-word matched control, fresh C-core ASan/UBSan and 24 release suites passed',flush=True)
