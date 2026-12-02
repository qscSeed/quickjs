from pathlib import Path
import json,hashlib,shutil
R=Path.cwd();O=R/'.obj-ic-proto-data';E=R/'doc/asm/inline-cache/evidence/proto-data';E.mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def cp(a,b):b.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(a,b)
for name in ['build.log','regression-plain.log','regression-tos.log','generator.log','asan.log','asan-results.json','pgo-smoke.log','test262-run.log','test262-results.json','bytecode-results.json','source-before.json','bytecode.log','plain-bytecode.log','tos-bytecode.log','micro.log','octane-retest.log','micro-retest.log','retest-environment.json','retest-steps.log','core-objects.json']:
 cp(O/name,E/name)
for sub in ['micro-retest','octane-retest','instructions']:shutil.copytree(O/sub,E/sub,dirs_exist_ok=True)
for mode in ['plain','tos','c']:
 for name in ['test262.conf','test262.log','errors.txt']:cp(O/mode/name,E/'correctness'/mode/name)
 if (O/mode/'parent-fixture.log').exists():cp(O/mode/'parent-fixture.log',E/'correctness'/mode/'parent-fixture.log')
rows=json.loads((O/'test262-results.json').read_text());proof={}
for mode in ['plain','tos']:
 m=json.loads((O/mode/'gen/manifest.json').read_text());assert m['profile']=='off'
 proof[mode]={k:m[k] for k in ['compiler','target','profile','ir_sha256','object_sha256','command','object_audit','unwind_audit']}
 proof[mode]['binaries']={name:sha(O/mode/name) for name in ['quickjs.o','libquickjs.a','octane','qjs','run-test262','test_ic_autoinit','test_ic_autoinit_asan']}
 for r in rows:
  if r['mode']==mode:assert r['binary_sha256']==proof[mode]['binaries']['run-test262'] and r['exact_upstream_failures']
for label,sub in [('generate','gen'),('use','use')]:
 m=json.loads((O/'profile/tos'/sub/'manifest.json').read_text());proof['pgo-'+label]={k:m[k] for k in ['compiler','target','profile','profile_sha256','ir_sha256','object_sha256','command','object_audit','unwind_audit']}
for name in ['workload.js','counts.txt']:cp(O/'profile/tos'/name,E/'profile'/name)
scored_sources=json.loads((O/'source-before.json').read_text())
sources=[*sorted((R/'tools/asmgen').glob('*.py')),R/'tools/asmgen/contract.json',R/'quickjs.c',*sorted(R.glob('quickjs-*.inc')),*sorted(R.glob('quickjs-*.h')),*sorted((R/'tests').glob('test_ic*.c')),*sorted((R/'tests').glob('ic-test*.h')),R/'tests/test_asm_raw.c']
(E/'validation.json').write_text(json.dumps(dict(parent='ad4e45b',accepted_original='68a1166',source_sha256={str(p.relative_to(R)):scored_sources.get(str(p.relative_to(R)),sha(p)) for p in sources},artifacts=proof,full_test262=rows),indent=2)+'\n')
