from pathlib import Path
import subprocess,shutil,json,hashlib
R=Path.cwd();O=R/'.obj-ic-normalize';N=O/'names';E=R/'doc/asm/inline-cache/evidence/keyed-names';E.mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def cp(src,dst):dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
for name in ['build.py','hash-width.py','fresh.js','fresh.py','fresh.log','names-fresh.py','names-fresh.log','regression.py','word-unit.log','word-build.log','word-profile.log','width-build.log','width-profile.log','names-build.log']:
 cp(O/name,E/name)
for sub in ['fresh','names-fresh']:
 shutil.copytree(O/sub,E/sub,dirs_exist_ok=True)
for name in ['unit.log','asan.py','asan.log','asan-results.json','pgo-smoke.py','pgo-smoke.log','validate.py','test262-results.json','test262-run.log','octane.py','octane.log','isolated.py','isolated.log','regression-plain.log','regression-tos.log','bytecode-results.json','plain-bytecode.log','tos-bytecode.log']:
 cp(N/name,E/name)
for sub in ['octane','isolated']:shutil.copytree(N/sub,E/sub,dirs_exist_ok=True)
for stage in ['word','width']:
 cp(O/stage/'keyed_backend.py',E/'variants'/stage/'keyed_backend.py')
 if stage=='word':
  for name in ['asan.py','asan.log','asan-results.json']:cp(O/stage/name,E/'variants'/stage/name)
  shutil.copytree(O/stage/'micro',E/'variants'/stage/'micro',dirs_exist_ok=True)
D=O/'diagnostic'
for name in ['probe.c','workload.js','build.py','build.log','plain-old.log','plain-new.log','tos-old.log','tos-new.log']:cp(D/name,E/'diagnostic'/name)
(E/'diagnostic/sources.json').write_text(json.dumps({v:{n:sha(D/v/n) for n in ['quickjs.c','quickjs-ic-runtime.inc']} for v in ['old','new']},indent=2)+'\n')
reproduce='''from pathlib import Path
import subprocess
R=Path.cwd();D=R/'.obj-ic-normalize/diagnostic';D.mkdir(parents=True,exist_ok=True)
for version in ['old','new']:
 (D/version).mkdir(exist_ok=True)
 for name in ['quickjs.c','quickjs-ic-runtime.inc']:
  data=subprocess.check_output(['git','show','6f15f71:'+name]) if version=='old' else (R/name).read_bytes()
  (D/version/name).write_bytes(data)
subprocess.run(['python3',str(D/'build.py')],check=True)
'''
(E/'diagnostic/reproduce.py').write_text(reproduce)
for mode in ['plain','tos','c']:
 for name in ['test262.conf','test262.log','errors.txt']:cp(N/mode/name,E/'correctness'/mode/name)
rows=json.loads((N/'test262-results.json').read_text())
for row in rows:assert row['exact_upstream_failures'] and row['binary_sha256']==sha(N/row['mode']/'run-test262')
proof={}
for mode in ['plain','tos']:
 m=json.loads((N/mode/'gen/manifest.json').read_text());assert m['profile']=='off'
 proof[mode]={k:m[k] for k in ['compiler','target','profile','ir_sha256','object_sha256','command','object_audit','unwind_audit']}
 proof[mode]['binaries']={name:sha(N/mode/name) for name in ['quickjs.o','libquickjs.a','octane','qjs','run-test262','test_ic_keyed','test_ic_keyed_asan']}
for label,sub in [('generate','gen'),('use','use')]:
 m=json.loads((N/'profile/tos'/sub/'manifest.json').read_text());proof['pgo-'+label]={k:m[k] for k in ['compiler','target','profile','profile_sha256','ir_sha256','object_sha256','command','object_audit','unwind_audit']}
for name in ['workload.js','counts.txt','keyed.profdata','keyed.profraw']:cp(N/'profile/tos'/name,E/'profile'/name)
source_paths=[*sorted((R/'tools/asmgen').glob('*.py')),R/'tools/asmgen/contract.json',R/'quickjs.c',*sorted(R.glob('quickjs-*.inc')),*sorted(R.glob('quickjs-*.h')),R/'tests/test_ic_keyed.c',R/'tests/test_ic_feedback.c']
(E/'validation.json').write_text(json.dumps(dict(parent='6f15f71',accepted_original='68a1166',targeted_before_keyed='09cf854',source_sha256={str(p.relative_to(R)):sha(p) for p in source_paths},artifacts=proof,full_test262=rows),indent=2)+'\n')
cp(O/'collect.py',E/'collect.py');print('EVIDENCE',E)
