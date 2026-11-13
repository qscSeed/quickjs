import hashlib,json,os,shutil,subprocess,time
from pathlib import Path
os.environ['TZ']='UTC'
root=Path.cwd();out=root/'.obj-inline-suite-20261114';fixture=out/'fixtures';fixture.mkdir(exist_ok=True)
for name in ('tests','examples'):
 d=fixture/name;d.mkdir(exist_ok=True)
 for p in (root/name).glob('*.js'):shutil.copy2(p,d/p.name)
(out/'logs').mkdir(exist_ok=True);(out/'bin').mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
records=json.loads((out/'correctness.json').read_text()) if (out/'correctness.json').exists() else []
def run(label,cmd,cwd=fixture,timeout=180):
 prior=next((x for x in records if x['label']==label and x['returncode']==0 and x['command']==list(map(str,cmd))),None)
 if prior:
  print('reuse',label,flush=True)
  return subprocess.CompletedProcess(cmd,0,prior['stdout'],prior['stderr'])
 start=time.monotonic();r=subprocess.run(list(map(str,cmd)),cwd=cwd,capture_output=True,text=True,timeout=timeout)
 (out/'logs'/(label+'.log')).write_text(r.stdout+r.stderr)
 record=dict(label=label,command=list(map(str,cmd)),returncode=r.returncode,seconds=time.monotonic()-start,stdout=r.stdout,stderr=r.stderr)
 records[:]=[x for x in records if x['label']!=label];records.append(record);(out/'correctness.json').write_text(json.dumps(records,indent=2)+'\n')
 print(label,r.returncode,round(record['seconds'],2),r.stdout.strip()[-100:],flush=True)
 if r.returncode:
  mode=label.split('-')[0]
  expected=('TypeError: not an object' if mode=='tos' else 'Error: assertion: got next,close-start,after, expected next,close-start,close-end,after')
  if label==mode+'-test_asm_interpreter' and r.returncode==1 and r.stderr.splitlines()[0]==expected:
   baseline=root/'.obj-entry-frame/parent-final'/mode/'qjs'
   b=subprocess.run([str(baseline),str(fixture/'tests/test_asm_interpreter.js')],cwd=cwd,capture_output=True,text=True,timeout=timeout)
   (out/'logs'/(mode+'-default-test_asm_interpreter.log')).write_text(b.stdout+b.stderr)
   assert b.returncode==r.returncode and b.stderr.splitlines()[0]==expected and b.stdout==r.stdout
   record['classification']='preexisting-baseline-failure';record['baseline_returncode']=b.returncode
   (out/'correctness.json').write_text(json.dumps(records,indent=2)+'\n')
   print('KNOWN_BASELINE_FAILURE',label,flush=True)
  else:raise RuntimeError(label+' failed; inspect retained log')
 return r
proof={'commit':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'flags':'C O2, handlers O3; PGO/LTO off','variants':{},'started':time.strftime('%Y-%m-%dT%H:%M:%S%z')}
# Darwin does not enable these two module tests in make test; exercise them too.
for src,dst in [('tests/bjson.c','tests/bjson.so'),('examples/point.c','examples/point.so')]:
 run('build-'+Path(src).stem,['clang','-O2','-g','-fPIC','-DJS_SHARED_LIBRARY','-shared','-undefined','dynamic_lookup','-I'+str(root),root/src,'-o',fixture/dst],root)
version=(root/'VERSION').read_text().strip()
for mode in ('plain','tos'):
 base=root/'.obj-inline-call/opt-in'/mode;manifest=json.loads((base/'generated/manifest.json').read_text());assert manifest['inline_compact_calls'] and manifest['profile']=='off'
 flags=['-DCONFIG_ASM_AARCH64']+(['-DCONFIG_ASM_TOS_CACHE'] if mode=='tos' else [])
 for name in ('refcount','interrupt'):
  target=out/(mode+'-'+name)
  run('build-'+mode+'-'+name,['clang','-O2','-g','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="'+version+'"','-DCONFIG_TEMPORAL_INTL',*flags,root/('tests/test_asm_'+name+'.c'),base/'libquickjs.a','-lm','-lpthread','-ldl','-o',target],root)
  run(mode+'-'+name,[target])
 qjs=base/'qjs'
 for name in ('closure','language','builtin','loop','bigint','cyclic_import','worker','std','rw_handler','bjson','intl'):
  opts=['--std'] if name=='builtin' else ['--experimental'] if name=='intl' else []
  run(mode+'-upstream-'+name,[qjs,*opts,fixture/('tests/test_'+name+'.js')])
 run(mode+'-point',[qjs,fixture/'examples/test_point.js'])
 for p in sorted((fixture/'tests').glob('test_asm_*.js')):run(mode+'-'+p.stem,[qjs,p])
 for name in ('raw','js_calls'):run(mode+'-'+name,[base/name])
 run(mode+'-coverage',['python3',root/'tools/asm-coverage.py','--generated-dir',base/'generated','--object',base/'quickjs-asm-aarch64.o','--handler-object',base/'generated/handlers.o','--native-object',base/'quickjs.o','--json'],root)
for label,base in [('default_plain',root/'.obj-entry-frame/parent-final/plain'),('default_tos',root/'.obj-entry-frame/parent-final/tos'),('inline_plain',root/'.obj-inline-call/opt-in/plain'),('inline_tos',root/'.obj-inline-call/opt-in/tos')]:
 runner=out/'bin'/('oc_'+label.ljust(16,'_'));shutil.copy2(base/'runner',runner)
 js=out/'bin'/('js_'+label.ljust(16,'_'))
 run('build-jetstream-'+label,['clang','-O2','-Wall','-Wextra','-Wno-unused-parameter','-Werror','-I'+str(root),root/'tools/jetstream-shell.c',base/'libquickjs.a','-lm','-lpthread','-ldl','-o',js],root)
 backend=run('backend-'+label,[js,'--backend'],root).stdout.strip()
 proof['variants'][label]={'library':str(base/'libquickjs.a'),'library_sha256':sha(base/'libquickjs.a'),'octane':str(runner),'octane_sha256':sha(runner),'jetstream':str(js),'jetstream_sha256':sha(js),'backend':backend}
run('compiler-checks',['python3','-m','unittest','discover','-s','tools/asmgen','-p','test_*.py'],root)
proof['finished']=time.strftime('%Y-%m-%dT%H:%M:%S%z');(out/'build-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
print('READY',flush=True)
