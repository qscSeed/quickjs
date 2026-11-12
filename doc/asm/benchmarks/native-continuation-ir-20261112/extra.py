import subprocess,json,pathlib,sys
root=pathlib.Path(sys.argv[1]);version=pathlib.Path('VERSION').read_text().strip();proof=[]
for mode in ('plain','tos'):
 flags=['-g','-O2','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="'+version+'"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']+(['-DCONFIG_ASM_TOS_CACHE'] if mode=='tos' else [])
 for test in ('refcount','interrupt'):
  binary=root/mode/test
  subprocess.run(['clang',*flags,'tests/test_asm_'+test+'.c',str(root/mode/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(binary)],check=True)
  x=subprocess.run([str(binary)],capture_output=True,text=True);print(mode,test,x.returncode,x.stdout[-200:],x.stderr[-300:],flush=True);proof.append(dict(mode=mode,test=test,returncode=x.returncode,stdout=x.stdout,stderr=x.stderr));assert not x.returncode
 for f in ['test_asm_frame_fallback.js','test_asm_compare.js','test_asm_truthy_paths.js','test_asm_cached_props.js','test_asm_indexed_paths.js','test_asm_constructors.js','test_asm_fast_calls.js','test_asm_apply.js','test_language.js','test_closure.js','test_loop.js','test_bigint.js','test_builtin.js']:
  if not pathlib.Path('tests',f).exists():continue
  x=subprocess.run([str(root/mode/'qjs'),'--std','tests/'+f],capture_output=True,text=True);print(mode,f,x.returncode,x.stdout[-100:],x.stderr[-200:],flush=True);proof.append(dict(mode=mode,test=f,returncode=x.returncode,stdout=x.stdout,stderr=x.stderr));assert not x.returncode
(root/'extra-tests.json').write_text(json.dumps(proof,indent=2)+'\n')
