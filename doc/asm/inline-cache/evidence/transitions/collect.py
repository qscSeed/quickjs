from pathlib import Path
import subprocess,shutil,json,hashlib
R=Path.cwd();O=R/'.obj-ic-transitions';E=R/'doc/asm/inline-cache/evidence/transitions';E.mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def cp(a,b):b.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(a,b)
for name in ['build.py','build.log','regression.py','regression-plain.log','regression-tos.log','transition-smoke.log','unit.log','guard-final.log','asan.py','asan.log','asan-results.json','pgo-smoke.py','pgo-smoke.log','validate.py','test262-run.log','test262-results.json','bytecode-results.json','plain-bytecode.log','tos-bytecode.log','micro.mjs','micro.py','micro.log','octane.py','octane.log','parent-put-field.s','current-put-field.s','FOLLOWUP.md']:
 cp(O/name,E/name)
for sub in ['micro','octane']:shutil.copytree(O/sub,E/sub,dirs_exist_ok=True)
for mode in ['plain','tos','c']:
 for name in ['test262.conf','test262.log','errors.txt']:cp(O/mode/name,E/'correctness'/mode/name)
rows=json.loads((O/'test262-results.json').read_text())
proof={}
for mode in ['plain','tos']:
 m=json.loads((O/mode/'gen/manifest.json').read_text());assert m['profile']=='off'
 proof[mode]={k:m[k] for k in ['compiler','target','profile','ir_sha256','object_sha256','command','object_audit','unwind_audit']}
 proof[mode]['binaries']={name:sha(O/mode/name) for name in ['quickjs.o','libquickjs.a','octane','qjs','run-test262','test_ic_transitions','test_ic_transitions_asan']}
 for r in rows:
  if r['mode']==mode:assert r['binary_sha256']==proof[mode]['binaries']['run-test262'] and r['exact_upstream_failures']
for label,sub in [('generate','gen'),('use','use')]:
 m=json.loads((O/'profile/tos'/sub/'manifest.json').read_text());proof['pgo-'+label]={k:m[k] for k in ['compiler','target','profile','profile_sha256','ir_sha256','object_sha256','command','object_audit','unwind_audit']}
for name in ['workload.js','counts.txt','keyed.profdata','keyed.profraw']:cp(O/'profile/tos'/name,E/'profile'/name)
sources=[*sorted((R/'tools/asmgen').glob('*.py')),R/'tools/asmgen/contract.json',R/'quickjs.c',*sorted(R.glob('quickjs-*.inc')),*sorted(R.glob('quickjs-*.h')),R/'tests/test_ic_transitions.c']
(E/'validation.json').write_text(json.dumps(dict(parent='74b98d3',accepted_original='68a1166',source_sha256={str(p.relative_to(R)):sha(p) for p in sources},artifacts=proof,full_test262=rows),indent=2)+'\n')
