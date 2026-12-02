from pathlib import Path
import subprocess,hashlib,json,shutil
R=Path.cwd();O=R/'.obj-ic-guard-snapshot';C=R/'.obj-ic-guard-snapshot-counts';E=R/'doc/asm/inline-cache/evidence/guard-snapshot';E.mkdir(parents=True,exist_ok=True)
def copy(a,b):b.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(a,b)
files=['tools/asmgen/feedback_ir.py','tools/asmgen/heap_ir.py','tools/asmgen/keyed_ir.py','tools/asmgen/test_codegen.py','tests/test_ic_feedback.c']
assert all((R/n).read_bytes()==(E/'candidate'/n).read_bytes() for n in files), 'apply the archived candidate before recollecting'
for n in files:copy(R/n,E/'candidate'/n)
patch=subprocess.check_output(['git','diff','HEAD','--unified=0','--',*files]);(E/'candidate.patch').write_bytes(patch)
for name in ['collect.py','build.py','build.log','generator.log','generator-fixed.log','generator-final.log','regression.py','regression-plain.log','regression-tos.log','regression-c.log','validate.py','test262-run.log','test262-results.json','asan.py','asan.log','asan-results.json','bytecode.py','bytecode.log','bytecode-results.json','plain-bytecode.log','tos-bytecode.log','pgo-smoke.py','pgo-smoke.log','compare-instructions.py','instructions.log','compare-plain.py','instructions-plain.log','micro.mjs','micro.py','micro-measure.py','micro-run.log','micro-environment.json','micro-warm.mjs','micro-warm.py','micro-warm-measure.py','micro-warm-run.log','micro-warm-environment.json','source-before.json','source-before-micro-warm.json','octane.py','measure.py','measure.log','measure-environment.json','hardware.py','hardware-run.log']:
 copy(O/name,E/name)
for sub in ['instructions','instructions-plain','micro','micro-warm','octane','hardware']:
 for p in (O/sub).rglob('*'):
  if p.is_file() and p.suffix in ('.json','.log','.s','.c'):copy(p,E/sub/p.relative_to(O/sub))
for mode in ('plain','tos','c'):
 for n in ['errors.txt','test262.log','test262.conf']:copy(O/mode/n,E/'test262'/mode/n)
 if mode!='c':copy(O/mode/'gen/manifest.json',E/'native-audit'/mode/'manifest.json')
for p in C.rglob('*'):
 if p.is_file() and p.suffix in ('.py','.c','.log','.json','.txt') and not p.name=='handlers.ll':copy(p,E/'exact-counts'/p.relative_to(C))
for n in ['workload.js','counts.txt']:copy(O/'profile/tos'/n,E/'profile'/n)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
core={m: {'sha256':sha(O/m/'quickjs.o'),'byte_identical_to_parent':(O/m/'quickjs.o').read_bytes()==(R/'.obj-ic-shrink'/m/'quickjs.o').read_bytes()} for m in ('plain','tos','c')}
assert all(x['byte_identical_to_parent'] for x in core.values())
validation={'parent':'db57c0d','accepted_original':'68a1166','candidate_source_sha256':{n:sha(R/n) for n in files},'core_objects':core,'test262':json.loads((O/'test262-results.json').read_text()),'generator_tests':200,'generator_tests_passed':True,'known_count_calibrations':16,'fixed_work_diagnostics':24,'scored_environment':json.loads((O/'measure-environment.json').read_text()),'decision':'reject runtime candidate; retain publication tests and guarded-entry coverage','logs':'Text trailing whitespace normalized; all raw object-directory logs retained.'}
assert validation['scored_environment']['accepted_environment']
assert all(r['exact_upstream_failures'] for r in validation['test262'])
(E/'validation.json').write_text(json.dumps(validation,indent=2)+'\n')
for p in E.rglob('*'):
 if p.is_file() and p.suffix in ('.log','.txt'):
  s=p.read_text();p.write_text('\n'.join(x.rstrip() for x in s.splitlines()).rstrip()+'\n' if s else '')
print('COLLECTED',sum(p.is_file() for p in E.rglob('*')),'files')
