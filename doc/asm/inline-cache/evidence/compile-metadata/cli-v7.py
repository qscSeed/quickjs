from pathlib import Path
import subprocess,json,hashlib,pty,os,select,time,re
R=Path.cwd();O=R/'.obj-ic-metadata';P=R.parent/'quickjs-llvm-ic'
f=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL']
def run(c,**kw):
 print('RUN',*map(str,c),flush=True);p=subprocess.run(list(map(str,c)),text=True,capture_output=True,timeout=20,**kw);print(p.stdout+p.stderr,flush=True);assert p.returncode==0;return p
run(['clang',*f,'qjsc.c',O/'c/libquickjs.a','-lm','-lpthread','-ldl','-o',O/'qjsc'])
run([O/'qjsc','-s','-c','-o',O/'repl-v7.c','-m','repl.js'])
run(['clang',*f,'-c',O/'repl-v7.c','-o',O/'repl-v7.o'])
def interactive(exe):
 master,slave=pty.openpty();p=subprocess.Popen([str(exe),'-i'],stdin=slave,stdout=slave,stderr=slave);os.close(slave);out=b''
 def prompt():
  nonlocal out
  start=len(out);deadline=time.monotonic()+10
  while time.monotonic()<deadline:
   if select.select([master],[],[],0.2)[0]:out+=os.read(master,65536)
   if b'qjs > ' in out[start:]:return
  raise RuntimeError('REPL prompt timeout')
 try:
  prompt();os.write(master,b'1 + 2\r');prompt()
  assert re.search(rb'\r?\n(?:\x1b\[[0-9;]*m)*3\r?\n',out),out
  os.write(master,b'\\q\r');p.wait(timeout=10);assert p.returncode==0
  print(out.decode(errors='replace'),flush=True)
 finally:
  if p.poll() is None:p.kill();p.wait()
  os.close(master)
 return p.returncode
rows=[]
for mode in ('plain','tos','c'):
 exe=O/mode/'qjs-v7-repl';run(['clang','-rdynamic',P/'.obj-ic-keyed'/mode/'qjs.o',O/'repl-v7.o',O/mode/'libquickjs.a','-lm','-lpthread','-ldl','-o',exe]);rc=interactive(exe);rows.append(dict(mode=mode,returncode=rc,sha256=hashlib.sha256(exe.read_bytes()).hexdigest()))
(O/'cli-v7-results.json').write_text(json.dumps(rows,indent=2)+'\n');print('V7 QJSC AND REPL PASS',flush=True)
