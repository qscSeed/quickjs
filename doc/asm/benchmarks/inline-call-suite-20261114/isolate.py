import hashlib,json,os,re,subprocess
from pathlib import Path
root=Path.cwd();out=root/'.obj-inline-suite-20261114';src=(root/'tests/test_asm_interpreter.js').read_text();names=re.findall(r'\btest_\w+\b',re.search(r'const tests = \[(.*?)\];',src,re.S)[1]);fixture=out/'interpreter-isolated.js'
fixture.write_text(src.replace('for (const test of tests) {','for (const test of tests) {\n    if (scriptArgs[1] !== test.name) continue;'))
variants={'default_plain':root/'.obj-entry-frame/parent-final/plain/qjs','inline_plain':root/'.obj-inline-call/opt-in/plain/qjs','default_tos':root/'.obj-entry-frame/parent-final/tos/qjs','inline_tos':root/'.obj-inline-call/opt-in/tos/qjs','original_C':out/'original-C-qjs'}
records=[]
for name in names:
 for label,binary in variants.items():
  r=subprocess.run([str(binary),str(fixture),name],capture_output=True,text=True,timeout=90,env={**os.environ,'TZ':'UTC'})
  records.append({'test':name,'variant':label,'returncode':r.returncode,'stdout':r.stdout,'stderr':r.stderr})
  if r.returncode:print(name,label,r.returncode,r.stderr.splitlines()[0],flush=True)
(out/'interpreter-isolated-results.json').write_text(json.dumps({'source_sha256':hashlib.sha256(src.encode()).hexdigest(),'fixture_sha256':hashlib.sha256(fixture.read_bytes()).hexdigest(),'runs':records},indent=2)+'\n')
for mode in ['plain','tos']:
 for name in names:
  b=next(x for x in records if x['variant']=='default_'+mode and x['test']==name);a=next(x for x in records if x['variant']=='inline_'+mode and x['test']==name)
  assert a['returncode']==b['returncode'] and a['stdout']==b['stdout'] and a['stderr']==b['stderr'],(mode,name)
print('All 15 individual integration tests match the corresponding default in both modes',flush=True)
