from pathlib import Path
import subprocess,shutil,json,os,hashlib,time,threading
root=Path('/Users/wangyimin/workspace/meituan/quickjs');r=root.parent/'quickjs-ic-bench/arm64-ras-js-calls-20261108';closed=r.parent/'arm64-closed-js-calls-20261108';v=r/'sanitize';v.mkdir(exist_ok=True)
# C core/header layout has not changed since the fully instrumented closed build.
old=json.loads((closed/'build-final.json').read_text())['source_sha256']
for name in ['quickjs.c','quickjs-asm.h','quickjs-asm-layout.h','quickjs-asm-bridge.inc']:
 assert hashlib.sha256((root/name).read_bytes()).hexdigest()==old[name],name
shutil.copy2(closed/'sanitize/libquickjs.a',v/'libquickjs.a');subprocess.run(['ar','rcs',str(v/'libquickjs.a'),str(root/'.obj-arm64/quickjs-asm-aarch64.o')],check=True)
for name,objs in [('qjs',[root/'.obj-arm64-sanitize/qjs.o',root/'.obj-arm64-sanitize/repl.o']),*[(n,[closed/'sanitize'/(n+'.o')]) for n in ['test_asm_js_calls','test_asm_raw','test_asm_refcount','test_asm_interrupt']]]:
 subprocess.run(['clang','-g','-fsanitize=address,undefined','-fno-omit-frame-pointer',*map(str,objs),str(v/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(v/name)],check=True)
cmds=json.loads((closed/'validation.json').read_text())
for mode in ['release','sanitize']:
 with (r/f'{mode}-validation.log').open('w') as f:
  for row in cmds:
   cmd=row['command'].copy()
   if mode=='sanitize':cmd[0]=str(v/('qjs' if cmd[0]=='./qjs' else Path(cmd[0]).name))
   p=subprocess.run(cmd,cwd=root,capture_output=True,text=True,env={**os.environ,'TZ':'UTC','ASAN_OPTIONS':'detect_leaks=0:halt_on_error=1','UBSAN_OPTIONS':'halt_on_error=1:print_stacktrace=1'},timeout=90)
   f.write(repr(cmd)+'\n'+p.stdout+p.stderr);f.flush();assert p.returncode==0,(cmd,p.stderr)
shutil.copy2(closed/'validation.json',r/'validation.json')
# A same-ABI one-word forced-C control must trigger the diagnostic assertion.
subprocess.run(['clang','-g',str(root/'.obj-arm64/tests/test_asm_js_calls.o'),str(r/'slow/quickjs-asm-aarch64.o'),str(root/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(r/'slow/test')],check=True)
p=subprocess.run([str(r/'slow/test')],capture_output=True,text=True);(r/'negative-control.log').write_text(p.stdout+p.stderr);assert p.returncode!=0 and 'js_asm_test_c_bytecode_calls == 0' in p.stderr
# Optional cache plus ELF compile, independently of performance runs.
tos=r/'tos';tos.mkdir(exist_ok=True)
subprocess.run(['clang','-g','-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE','-c',str(root/'quickjs-asm-aarch64.S'),'-o',str(tos/'quickjs-asm-aarch64.o')],check=True)
subprocess.run(['clang','-g',str(root/'.obj-arm64/tests/test_asm_js_calls.o'),str(tos/'quickjs-asm-aarch64.o'),str(root/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(tos/'test')],check=True)
p=subprocess.run([str(tos/'test')],capture_output=True,text=True);(r/'tos-validation.log').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
subprocess.run(['clang','-target','aarch64-linux-gnu','-DCONFIG_ASM_AARCH64','-c',str(root/'quickjs-asm-aarch64.S'),'-o',str(r/'linux-compile.o')],check=True)
p=subprocess.run(['python3',str(root/'tools/asm-coverage.py'),'--object',str(root/'.obj-arm64/quickjs-asm-aarch64.o')],capture_output=True,text=True);(r/'coverage.log').write_text(p.stdout+p.stderr);assert p.returncode==0
p=subprocess.run([str(root/'qjs'),'tests/test_asm_interpreter.js'],cwd=root,capture_output=True,text=True,env={**os.environ,'TZ':'UTC'},timeout=90);(r/'integration-known-failure.log').write_text(p.stdout+p.stderr);assert p.returncode!=0 and 'close-end' in p.stderr
(r/'build-final.json').write_text(json.dumps({'base_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip(),'state_payload_bytes':144,'state_with_scratch_bytes':176,'child_header_bytes':272,'source_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [root/'quickjs.c',*root.glob('quickjs-asm*')] if p.is_file()},'sanitizer_C_reused_from':str(closed/'sanitize'),'sanitizer_C_identity_verified':True,'assembly_memory_not_instrumented':True},indent=2)+'\n')
print('Release/sanitizers/TOS/ELF/negative control passed',flush=True)
# One complete bytecode suite, with a wall/monotonic clock discontinuity monitor.
run=r/'runtime';run.mkdir(exist_ok=True);stop=threading.Event();events=[];pairs=[]
def monitor():
 prev=(time.time(),time.monotonic());pairs.append(prev)
 while not stop.wait(.05):
  cur=(time.time(),time.monotonic());dr=cur[0]-prev[0];dm=cur[1]-prev[1]
  if abs(dr-dm)>.1:events.append(dict(realtime=cur[0],monotonic=cur[1],realtime_delta=dr,monotonic_delta=dm))
  prev=cur
 pairs.append((time.time(),time.monotonic()))
t=threading.Thread(target=monitor);t.start();cmd=[str(r/'bin/octane-asm'),'--run',str(r.parent/'arm64-bytecode-20261108/bytecode')];start=time.monotonic()
try:p=subprocess.run(cmd,cwd=run,capture_output=True,text=True,env={**os.environ,'TZ':'UTC'},timeout=300)
finally:stop.set();t.join()
(r/'octane.log').write_text(p.stdout+p.stderr);(r/'octane.json').write_text(json.dumps(dict(command=cmd,returncode=p.returncode,seconds=time.monotonic()-start,clock_jumps=events,clock_endpoints=pairs,purpose='one full-suite correctness smoke; not repeated score comparison'),indent=2)+'\n');print(p.stdout+p.stderr,flush=True);assert p.returncode==0
