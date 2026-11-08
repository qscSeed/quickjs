from pathlib import Path
import subprocess,shutil,json,os,re,time
root=Path('/Users/wangyimin/workspace/meituan/quickjs');r=root.parent/'quickjs-ic-bench/arm64-call-path-audit-20261108';old=r.parent/'arm64-ras-js-calls-20261108';closed=r.parent/'arm64-closed-js-calls-20261108';v=r/'sanitize';v.mkdir(exist_ok=True)
def words(obj):
 s=subprocess.check_output(['/Library/Developer/CommandLineTools/usr/bin/llvm-objdump','-s','--section=__text',str(obj)],text=True)
 return [w for l in s.splitlines() if re.match(r'^\s*[0-9a-f]{4,} ',l) for w in l.split()[1:5]]
assert words(root/'.obj-arm64/quickjs-asm-aarch64.o')==words(r/'both/quickjs-asm-aarch64.o'),'production must match measured candidate'
shutil.copy2(old/'sanitize/libquickjs.a',v/'libquickjs.a');subprocess.run(['ar','rcs',str(v/'libquickjs.a'),str(root/'.obj-arm64/quickjs-asm-aarch64.o')],check=True)
for name,objs in [('qjs',[root/'.obj-arm64-sanitize/qjs.o',root/'.obj-arm64-sanitize/repl.o']),*[(n,[closed/'sanitize'/(n+'.o')]) for n in ['test_asm_js_calls','test_asm_raw','test_asm_refcount','test_asm_interrupt']]]:
 subprocess.run(['clang','-g','-fsanitize=address,undefined','-fno-omit-frame-pointer',*map(str,objs),str(v/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(v/name)],check=True)
checks=[]
for mode in ['release','sanitize']:
 with (r/f'final-{mode}-validation.log').open('w') as f:
  for row in json.loads((old/'validation.json').read_text()):
   cmd=row['command'].copy()
   if mode=='sanitize':cmd[0]=str(v/('qjs' if cmd[0]=='./qjs' else Path(cmd[0]).name))
   p=subprocess.run(cmd,cwd=root,capture_output=True,text=True,env={**os.environ,'TZ':'UTC','ASAN_OPTIONS':'detect_leaks=0:halt_on_error=1','UBSAN_OPTIONS':'halt_on_error=1:print_stacktrace=1'},timeout=90);f.write(repr(cmd)+'\n'+p.stdout+p.stderr);f.flush();checks.append(dict(mode=mode,command=cmd,returncode=p.returncode));assert p.returncode==0,(cmd,p.stderr)
(r/'final-validation.json').write_text(json.dumps(checks,indent=2)+'\n')
tos=r/'tos';tos.mkdir(exist_ok=True);subprocess.run(['clang','-g','-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE','-c',str(root/'quickjs-asm-aarch64.S'),'-o',str(tos/'quickjs-asm-aarch64.o')],check=True)
subprocess.run(['clang','-g',str(root/'.obj-arm64/tests/test_asm_js_calls.o'),str(tos/'quickjs-asm-aarch64.o'),str(root/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(tos/'test')],check=True);p=subprocess.run([str(tos/'test')],capture_output=True,text=True);(r/'final-tos-validation.log').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
subprocess.run(['clang','-target','aarch64-linux-gnu','-DCONFIG_ASM_AARCH64','-c',str(root/'quickjs-asm-aarch64.S'),'-o',str(r/'final-linux.o')],check=True)
p=subprocess.run(['python3',str(root/'tools/asm-coverage.py'),'--object',str(root/'.obj-arm64/quickjs-asm-aarch64.o')],capture_output=True,text=True);(r/'final-coverage.log').write_text(p.stdout+p.stderr);assert p.returncode==0
p=subprocess.run([str(root/'qjs'),'tests/test_asm_interpreter.js'],cwd=root,capture_output=True,text=True,env={**os.environ,'TZ':'UTC'},timeout=90);(r/'final-integration-known-failure.log').write_text(p.stdout+p.stderr);assert p.returncode!=0 and 'close-end' in p.stderr
print('Production matches measured candidate; release, ASan/UBSan, TOS, ELF checks passed',flush=True)
subprocess.run(['clang','-O2','-g',str(root/'tools/octane-bytecode.c'),str(root/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(r/'bin/octane-final')],check=True)
run=r/'runtime';run.mkdir(exist_ok=True);cmd=[str(r/'bin/octane-final'),'--run',str(old.parent/'arm64-bytecode-20261108/bytecode')];t=time.monotonic();p=subprocess.run(cmd,cwd=run,capture_output=True,text=True,env={**os.environ,'TZ':'UTC'},timeout=300)
(r/'final-octane.log').write_text(p.stdout+p.stderr);(r/'final-octane.json').write_text(json.dumps(dict(command=cmd,returncode=p.returncode,seconds=time.monotonic()-t,purpose='one bytecode-only complete-suite correctness smoke, not an aggregate performance comparison'),indent=2)+'\n');print(p.stdout+p.stderr,flush=True);assert p.returncode==0
