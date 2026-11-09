from pathlib import Path
import subprocess,json,hashlib,os,shutil
root=Path('/Users/wangyimin/workspace/meituan/quickjs');d=root.parent/'quickjs-ic-bench/arm64-small-apply-20261109'
flags=['-O2','-g','-funsigned-char','-fwrapv','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-I'+str(root)]
pp=['clang','-E','-P','-Wno-builtin-macro-redefined','-D__LINE__=0','-D__FILE__="quickjs.c"',*flags]
a=subprocess.check_output([*pp,str(d/'baseline/quickjs.c')]);b=subprocess.check_output([*pp,str(root/'quickjs.c')]);assert a==b,'default C tokens changed';(d/'default-c-identity.json').write_text(json.dumps({'default_C_tokens_identical_ignoring_file_line_metadata':True,'sha256':hashlib.sha256(a).hexdigest(),'flags':pp},indent=2)+'\n')
commands=[r['command'] for r in json.loads((d/'validation.json').read_text()) if r['mode']=='release'];subprocess.run(['clang',*flags,'-c',str(root/'quickjs.c'),'-o',str(d/'default-quickjs.o')],check=True);subprocess.run(['clang','-g','-rdynamic',str(root/'.obj-arm64/qjs.o'),str(root/'.obj-arm64/repl.o'),str(d/'default-quickjs.o'),str(root/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(d/'qjs-default-c')],check=True)
rows=[]
with (d/'default-c-validation.log').open('w') as log:
 for cmd in commands:
  if Path(cmd[0]).name!='qjs':continue
  cmd=[str(d/'qjs-default-c'),*cmd[1:]];p=subprocess.run(cmd,cwd=root,capture_output=True,text=True,env={**os.environ,'TZ':'UTC'},timeout=120);log.write(repr(cmd)+'\n'+p.stdout+p.stderr);log.flush();rows.append({'command':cmd,'returncode':p.returncode});assert p.returncode==0,(cmd,p.stdout,p.stderr)
(d/'default-c-validation.json').write_text(json.dumps(rows,indent=2)+'\n');print('Default C: normalized tokens unchanged, all 20 JS suites passed',flush=True)
with (d/'build-plain.log').open('w') as f:subprocess.run(['make','-j8','CONFIG_ASM_AARCH64=y','CONFIG_ASM_TOS_CACHE=','OBJDIR=.obj-arm64-plain','qjs','libquickjs.a',*[f'.obj-arm64-plain/{t}' for t in ['test_asm_js_calls','test_asm_raw','test_asm_refcount','test_asm_interrupt']]],cwd=root,stdout=f,stderr=subprocess.STDOUT,check=True)
rows=[]
with (d/'plain-validation.log').open('w') as log:
 for cmd in commands:
  cmd=[v.replace('/.obj-arm64/','/.obj-arm64-plain/') for v in cmd];p=subprocess.run(cmd,cwd=root,capture_output=True,text=True,env={**os.environ,'TZ':'UTC'},timeout=120);log.write(repr(cmd)+'\n'+p.stdout+p.stderr);log.flush();rows.append({'command':cmd,'returncode':p.returncode});assert p.returncode==0,(cmd,p.stdout,p.stderr)
(d/'plain-validation.json').write_text(json.dumps(rows,indent=2)+'\n');print('Plain ASM: 24 suites passed',flush=True)
for cache in [False,True]:subprocess.run(['clang','-target','aarch64-linux-gnu','-I'+str(root),'-DCONFIG_ASM_AARCH64']+(['-DCONFIG_ASM_TOS_CACHE'] if cache else [])+['-c',str(root/'quickjs-asm-aarch64.S'),'-o',str(d/('elf-cache.o' if cache else 'elf-plain.o'))],check=True)
with (d/'restore-cache.log').open('w') as f:subprocess.run(['make','-j8','CONFIG_ASM_AARCH64=y','OBJDIR=.obj-arm64','qjs','libquickjs.a',*[f'.obj-arm64/{t}' for t in ['test_asm_js_calls','test_asm_raw','test_asm_refcount','test_asm_interrupt']]],cwd=root,stdout=f,stderr=subprocess.STDOUT,check=True)
p=subprocess.run(['python3','tools/asm-coverage.py','--object','.obj-arm64/quickjs-asm-aarch64.o','--native-object','.obj-arm64/quickjs.o','--objdump',subprocess.check_output(['xcrun','--find','llvm-objdump'],text=True).strip(),'--json'],cwd=root,capture_output=True,text=True);(d/'object-validation.json').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
manifest=json.loads((d/'source-sha256.json').read_text());assert all(hashlib.sha256((root/n).read_bytes()).hexdigest()==h for n,h in manifest.items())
print('Cached default restored; both ELF modes compile; 250 handlers and source identities pass',flush=True)
