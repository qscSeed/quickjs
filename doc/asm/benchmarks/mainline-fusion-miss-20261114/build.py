import hashlib,json,shutil,subprocess
from pathlib import Path
out=Path('.obj-fusion-miss-20261114/peek-first');out.mkdir();version=Path('VERSION').read_text().strip();records=[]
def run(name,cmd):
 r=subprocess.run(list(map(str,cmd)),capture_output=True,text=True);records.append({'name':name,'command':list(map(str,cmd)),'returncode':r.returncode,'stdout':r.stdout,'stderr':r.stderr});(out/'checks.json').write_text(json.dumps(records,indent=2)+'\n')
 if r.returncode:raise RuntimeError(name+'\n'+r.stdout+r.stderr)
 print(name,r.stdout.strip()[-100:],flush=True)
flags=['-g','-O2','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="'+version+'"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']
for mode in ['tos']:
 p=out/mode;p.mkdir();base=Path('.obj-mainline-port-20261114')/mode;f=flags+(['-DCONFIG_ASM_TOS_CACHE'] if mode=='tos' else [])
 run(mode+'-gen',['python3','tools/asmgen/generate.py','--check','--output-dir',p/'generated',*(['--tos'] if mode=='tos' else [])])
 shutil.copy2(Path('.obj-mainline-fusion-20261114/final')/mode/'quickjs.o',p/'quickjs.o')
 run(mode+'-asm',['clang','-g','-I'+str(p/'generated'),*f[-(2 if mode=='tos' else 1):],'-c','quickjs-asm-aarch64.S','-o',p/'quickjs-asm-aarch64.o'])
 shutil.copy2(base/'libquickjs.a',p/'libquickjs.a');run(mode+'-ar',['ar','r',p/'libquickjs.a',p/'quickjs.o',p/'quickjs-asm-aarch64.o',p/'generated/handlers.o'])
 front=Path('../quickjs-llvm-handlers/.obj-handlerc-all-ir/stage1')/mode
 run(mode+'-qjs',['clang','-g','-rdynamic','-o',p/'qjs',front/'qjs.o',front/'repl.o',p/'libquickjs.a','-lm','-lpthread','-ldl'])
 run(mode+'-runner',['clang','-O2','-I.','tools/octane-bytecode.c',p/'libquickjs.a','-lm','-lpthread','-ldl','-o',p/'runner'])
 for test in ['captured_poll','typed_store','proto_lookup','raw','js_calls','refcount','interrupt']:
  run(mode+'-build-'+test,['clang',*f,'tests/test_asm_'+test+'.c',p/'libquickjs.a','-lm','-lpthread','-ldl','-o',p/test]);run(mode+'-'+test,[p/test])
 for name in ['test_asm_captured_cache.js','test_asm_numeric_paths.js','test_asm_indexed_paths.js','test_asm_codegen.js','test_asm_cached_properties.js','test_asm_tos.js','test_asm_protocols.js','test_asm_inline_calls.js','test_asm_frame_fallback.js','test_asm_fast_paths.js','test_language.js','test_closure.js','test_loop.js']:
  run(mode+'-'+name,[p/'qjs','tests/'+name])
print('COMPLETE',flush=True)
