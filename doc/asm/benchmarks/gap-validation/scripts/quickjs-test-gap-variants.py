from pathlib import Path
import subprocess,json,os
r=Path('/Users/wangyimin/workspace/meituan/quickjs-ic-bench/arm64-gap-validation-20261108');cwd=Path('/Users/wangyimin/workspace/meituan/quickjs');checks=[]
upstream=[['tests/test_closure.js'],['tests/test_language.js'],['--std','tests/test_builtin.js'],['tests/test_loop.js'],['tests/test_bigint.js'],['tests/test_cyclic_import.js'],['tests/test_worker.js'],['tests/test_std.js'],['tests/test_rw_handler.js'],['--experimental','tests/test_intl.js']]
directed=[['tests/test_asm_compare.js'],['tests/test_asm_bindings.js'],['tests/test_asm_fast_paths.js'],['tests/test_asm_tos.js']]
with (r/'validation.log').open('w') as log:
 for variant in ['base','property','entry','lean','both']:
  commands=[[str(r/f'bin/qjs-{variant}'),*args] for args in upstream+directed]
  if variant in ['entry','lean','both']:
   commands += [[str(r/f'bin/{t}-{variant}')] for t in ['test_asm_raw','test_asm_refcount']]
  for cmd in commands:
   p=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True,env={**os.environ,'TZ':'UTC'},timeout=90)
   log.write(repr(cmd)+'\n'+p.stdout+p.stderr);log.flush();checks.append({'variant':variant,'command':cmd,'returncode':p.returncode});assert p.returncode==0,(cmd,p.stderr)
  print('passed',variant,flush=True)
(r/'validation.json').write_text(json.dumps(checks,indent=2)+'\n')
