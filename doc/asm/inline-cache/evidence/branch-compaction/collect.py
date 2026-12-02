from pathlib import Path
import json,shutil,hashlib,subprocess
R=Path.cwd();O=R/'.obj-ic-shrink';E=R/'doc/asm/inline-cache/evidence/branch-compaction';E.mkdir(parents=True,exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def copy(a,b):
 b.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(a,b)
for name in ['collect.py','build.py','build.log','checks.py','checks.log','workflow-resume.json','checks-plain.log','checks-tos.log','checks-c.log','asan.log','differential.log','regression.py','validate.py','test262-results.json','test262-run.log','bytecode.py','bytecode.log','bytecode-results.json','plain-bytecode.log','tos-bytecode.log','diagnose.py','diagnose.log','diagnose-fixed.log','codeload.py','codeload-run.log','octane.py','measure.py','measure.log','measure-environment.json','growth.c','growth.py','growth-run.log','generator.log','layout.log','regexp.py','regexp-run.log']:
 copy(O/name,E/name)
for sub in ['diagnostic','codeload','octane','growth','regexp']:
 for f in (O/sub).rglob('*'):
  if f.is_file() and f.suffix in ('.json','.log') and 'source' not in f.parts:
   copy(f,E/sub/f.relative_to(O/sub))
for f in (R/'.obj-ic-compile-phases').rglob('*'):
 if f.is_file() and f.suffix in ('.json','.log','.py') and 'source' not in f.parts:
  copy(f,E/'original-diagnostic'/f.relative_to(R/'.obj-ic-compile-phases'))
for mode in ['plain','tos','c']:
 for name in ['test262.log','errors.txt','test262.conf']:
  copy(O/mode/name,E/'test262'/mode/name)
files=['quickjs.c','quickjs-bytecode-shrink.inc','Makefile','tests/test_bc_shrink.c']
patch=subprocess.check_output(['git','diff','HEAD','--unified=0','--','quickjs.c','Makefile'])
for name in ['quickjs-bytecode-shrink.inc','tests/test_bc_shrink.c']:
 p=subprocess.run(['git','diff','--no-index','--unified=0','--','/dev/null',name],capture_output=True)
 assert p.returncode==1,p.stderr
 patch+=p.stdout
(E/'candidate.patch').write_bytes(patch)
for name in ['quickjs-bytecode-shrink.inc','tests/test_bc_shrink.c']:
 copy(R/name,E/'candidate'/name)
objects={}
for mode in ['plain','tos']:
 objects[mode]={}
 for name in ['handlers.o','quickjs-asm-aarch64.o']:
  a=subprocess.check_output(['ar','p',str(O/mode/'libquickjs.a'),name]);b=subprocess.check_output(['ar','p',str(R/'.obj-ic-autoinit'/mode/'libquickjs.a'),name]);assert a==b
  objects[mode][name]={'sha256':hashlib.sha256(a).hexdigest(),'byte_identical_to_parent':True}
manifest={'parent_revision':'22e0cce','parent_runtime':'ad4e45b','accepted_original':'68a1166','candidate_source_sha256':{n:sha(R/n) for n in files},'native_objects':objects,'pinned_test262_corpus':'7ab7fafa0003f73fc85c1b95d88094d33f7eb8bd','test262':json.loads((O/'test262-results.json').read_text()),'non_pgo_non_lto':True,'evidence_text_logs':'Trailing whitespace normalized; raw object-directory logs retained.'}
assert all(x['exact_upstream_failures'] for x in manifest['test262'])
assert json.loads((O/'measure-environment.json').read_text())['accepted_environment']
assert json.loads((O/'codeload/results.json').read_text())['metadata']['accepted_environment']
assert json.loads((O/'regexp/results.json').read_text())['metadata']['accepted_environment']
(E/'validation.json').write_text(json.dumps(manifest,indent=2)+'\n')
for f in E.rglob('*'):
 if f.is_file() and f.suffix in ('.txt','.log'):
  s=f.read_text();f.write_text('\n'.join(x.rstrip() for x in s.splitlines()).rstrip()+'\n' if s else '')
print('COLLECTED',len([f for f in E.rglob('*') if f.is_file()]),'files')
