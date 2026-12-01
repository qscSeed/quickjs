from pathlib import Path
import hashlib,json,shutil,subprocess
R=Path.cwd();O=R/'.obj-ic-keyed';E=R/'doc/asm/inline-cache/evidence/keyed';E.mkdir(parents=True,exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for name in ['build.py','build.log','finalize.py','finalize.log','smoke.py','asan.py','asan.log','asan-results.json','validate.py','test262-results.json','test262-run.log','unittest.log','pgo-smoke.py','pgo-smoke.log','octane.py','octane.log']:
 shutil.copy2(O/name,E/name)
for sub in ['micro','octane']:
 shutil.copytree(O/sub,E/sub,dirs_exist_ok=True)
for mode in ['plain','tos','c']:
 p=E/'correctness'/mode;p.mkdir(parents=True,exist_ok=True)
 for name in ['test262.conf','test262.log','errors.txt']:shutil.copy2(O/mode/name,p/name)
rows=json.loads((O/'test262-results.json').read_text())
for row in rows:
 assert row['exact_upstream_failures'] and row['binary_sha256']==sha(O/row['mode']/'run-test262')
proofs={}
for mode in ['plain','tos']:
 m=json.loads((O/mode/'gen/manifest.json').read_text());assert m['profile']=='off'
 proofs[mode]={k:m[k] for k in ['compiler','target','profile','ir_sha256','object_sha256','contract_sha256','command','object_audit','unwind_audit']}
 proofs[mode]['keyed_functions']=[f for f in m['functions'] if f['entry_abi']=='keyed' or (f.get('native_role') or '').startswith('property_key_')]
 proofs[mode]['binary_sha256']={name:sha(O/mode/name) for name in ['quickjs.o','quickjs-asm-aarch64.o','libquickjs.a','octane','qjs','qjs-before','run-test262','test_ic_keyed','test_ic_keyed_asan']}
for label,sub in [('pgo-generate','gen'),('pgo-use','use')]:
 m=json.loads((O/'profile/tos'/sub/'manifest.json').read_text())
 proofs[label]={k:m[k] for k in ['compiler','target','profile','profile_sha256','ir_sha256','object_sha256','command','object_audit','unwind_audit']}
(P:=E/'profile').mkdir(exist_ok=True)
for name in ['workload.js','keyed.profraw','keyed.profdata','counts.txt']:shutil.copy2(O/'profile/tos'/name,P/name)
source_paths=[*sorted((R/'tools/asmgen').glob('*.py')),R/'tools/asmgen/contract.json',*sorted(R.glob('quickjs*.h')),*sorted(R.glob('quickjs*.inc')),*sorted(R.glob('quickjs*.c')),R/'tests/test_ic_keyed.c',R/'Makefile']
(E/'validation.json').write_text(json.dumps(dict(parent='a3c31da',accepted_baseline='68a1166',source_sha256={str(p.relative_to(R)):sha(p) for p in source_paths},artifacts=proofs,full_test262=rows),indent=2)+'\n')
print('EVIDENCE',E,flush=True)
