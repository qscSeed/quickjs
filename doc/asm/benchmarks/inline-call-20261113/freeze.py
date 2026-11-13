import hashlib,json,shutil,subprocess,sys
from pathlib import Path
out=Path(sys.argv[1]);out.mkdir(exist_ok=False)
def run(cmd):return subprocess.run(list(map(str,cmd)),capture_output=True,text=True,check=True)
proof={'flags':'handlers O3, C O2, no PGO/LTO','source_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [*Path('tools/asmgen').glob('*.py'),Path('tools/asmgen/contract.json'),Path('quickjs-asm-aarch64.S'),Path('quickjs-asm-calls.S.inc')]},'modes':{}}
for mode in ('plain','tos'):
 p=out/mode;p.mkdir();base=Path('.obj-entry-frame/inline-call')/mode
 cmd=['python3','tools/asmgen/generate.py','--check','--inline-compact-calls','--output-dir',p/'generated']
 if mode=='tos':cmd+=['--tos']
 run(cmd);flags=['-DCONFIG_ASM_AARCH64']+(['-DCONFIG_ASM_TOS_CACHE'] if mode=='tos' else [])
 run(['clang','-g','-I'+str(p/'generated'),*flags,'-c','quickjs-asm-aarch64.S','-o',p/'quickjs-asm-aarch64.o'])
 shutil.copy2(base/'libquickjs.a',p/'libquickjs.a');run(['ar','r',p/'libquickjs.a',p/'quickjs-asm-aarch64.o',p/'generated/handlers.o'])
 origin=Path('../quickjs-llvm-handlers/.obj-handlerc-all-ir/stage1')/mode
 run(['clang','-g','-rdynamic','-o',p/'qjs',origin/'qjs.o',origin/'repl.o',p/'libquickjs.a','-lm','-lpthread','-ldl'])
 run(['clang','-O2','-Wall','-Wextra','-Wno-unused-parameter','-Werror','-I.','tools/octane-bytecode.c',p/'libquickjs.a','-lm','-lpthread','-ldl','-o',p/'runner'])
 tests=[]
 for name in ('test_asm_codegen.js','test_asm_frame_fallback.js','test_asm_constructors.js'):
  r=run([p/'qjs','tests/'+name]);tests.append({'name':name,'stdout':r.stdout});print(mode,name,r.stdout[-90:].strip(),flush=True)
 for name in ('refcount','interrupt'):
  version=Path('VERSION').read_text().strip()
  run(['clang','-O2','-g','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="'+version+'"','-DCONFIG_TEMPORAL_INTL',*flags,'tests/test_asm_'+name+'.c',p/'libquickjs.a','-lm','-lpthread','-ldl','-o',p/name])
  r=run([p/name]);tests.append({'name':name,'stdout':r.stdout});print(mode,name,r.stdout[-90:].strip(),flush=True)
 proof['modes'][mode]={'tests':tests,'qjs_sha256':hashlib.sha256((p/'qjs').read_bytes()).hexdigest(),'manifest':json.loads((p/'generated/manifest.json').read_text())['object_audit']}
 (out/'proof.json').write_text(json.dumps(proof,indent=2)+'\n')
