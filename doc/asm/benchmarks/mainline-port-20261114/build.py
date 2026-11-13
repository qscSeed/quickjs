import hashlib,json,shutil,subprocess,time
from pathlib import Path
root=Path.cwd();out=root/'.obj-mainline-port-20261114';version=(root/'VERSION').read_text().strip();records=[]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(label,cmd):
 r=subprocess.run(list(map(str,cmd)),capture_output=True,text=True)
 records.append({'label':label,'command':list(map(str,cmd)),'returncode':r.returncode,'stdout':r.stdout,'stderr':r.stderr})
 (out/'checks.json').write_text(json.dumps(records,indent=2)+'\n')
 if r.returncode:raise RuntimeError(label+'\n'+r.stdout+r.stderr)
 print(label,r.stdout.strip()[-120:],flush=True)
 return r
flags=['-g','-O2','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="'+version+'"','-DCONFIG_TEMPORAL_INTL']
proof={'parent':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'mainline':subprocess.check_output(['git','rev-parse','master'],text=True).strip(),'flags':flags,'handlers':'O3, default shared-call path','PGO':False,'LTO':False,'source_sha256':{str(p):sha(p) for p in [Path('quickjs.c'),Path('libregexp.c'),Path('libregexp-exec.inc'),Path('quickjs-asm-properties-runtime.inc'),Path('quickjs-asm.h')]},'modes':{}}
for mode in ('plain','tos'):
 d=out/mode;d.mkdir();base=root/'.obj-entry-frame/parent-final'/mode;opt=flags+['-DCONFIG_ASM_AARCH64']+(['-DCONFIG_ASM_TOS_CACHE'] if mode=='tos' else [])
 gen=['python3','tools/asmgen/generate.py','--check','--output-dir',d/'generated']+(['--tos'] if mode=='tos' else [])
 run(mode+'-generate',gen)
 run(mode+'-core',['clang',*opt,'-c','quickjs.c','-o',d/'quickjs.o'])
 run(mode+'-regexp',['clang',*opt,'-c','libregexp.c','-o',d/'libregexp.o'])
 run(mode+'-asm',['clang','-g','-I'+str(d/'generated'),*opt[-(2 if mode=='tos' else 1):],'-c','quickjs-asm-aarch64.S','-o',d/'quickjs-asm-aarch64.o'])
 shutil.copy2(base/'libquickjs.a',d/'libquickjs.a')
 run(mode+'-archive',['ar','r',d/'libquickjs.a',d/'quickjs.o',d/'libregexp.o',d/'quickjs-asm-aarch64.o',d/'generated/handlers.o'])
 front=root/'../quickjs-llvm-handlers/.obj-handlerc-all-ir/stage1'/mode
 run(mode+'-qjs',['clang','-g','-rdynamic','-o',d/'qjs',front/'qjs.o',front/'repl.o',d/'libquickjs.a','-lm','-lpthread','-ldl'])
 run(mode+'-runner',['clang','-O2','-I.','tools/octane-bytecode.c',d/'libquickjs.a','-lm','-lpthread','-ldl','-o',d/'runner'])
 for name in ['line_col','define_plain','refcount','interrupt','raw','js_calls']:
  run(mode+'-build-'+name,['clang',*opt,'tests/test_asm_'+name+'.c',d/'libquickjs.a','-lm','-lpthread','-ldl','-o',d/name])
  run(mode+'-'+name,[d/name])
 for name in ['test_asm_codegen.js','test_asm_inline_calls.js','test_asm_frame_fallback.js','test_asm_constructors.js','test_asm_protocols.js','test_asm_fast_paths.js','test_asm_cached_properties.js','test_language.js','test_closure.js','test_loop.js','test_bigint.js']:
  run(mode+'-'+name,[d/'qjs','tests/'+name])
 for disabled in ['-DQJS_ASM_DEFINE_PLAIN=0']:
  run(mode+'-build-disabled-define',['clang',*opt,disabled,'tests/test_asm_define_plain.c',d/'libquickjs.a','-lm','-lpthread','-ldl','-o',d/'define_disabled'])
  run(mode+'-disabled-define',[d/'define_disabled'])
 proof['modes'][mode]={'library_sha256':sha(d/'libquickjs.a'),'runner_sha256':sha(d/'runner'),'qjs_sha256':sha(d/'qjs'),'generated':json.loads((d/'generated/manifest.json').read_text())['object_audit']}
 (out/'proof.json').write_text(json.dumps(proof,indent=2)+'\n')
# Keep the original switch executor as the oracle in the same process.
renames=['lre_compile','lre_exec','lre_get_alloc_count','lre_get_capture_count','lre_get_flags','lre_get_groupnames','lre_parse_escape']
run('regexp-oracle',['clang',*flags,*['-D'+n+'=oracle_'+n for n in renames],'-c','libregexp.c','-o',out/'regexp-switch.o'])
run('regexp-differential-build',['clang',*flags,'tests/test_regexp_differential.c',out/'regexp-switch.o',out/'plain/libregexp.o',root/'../quickjs-llvm-handlers/.obj-handlerc-all-ir/stage1/plain/libquickjs.a','-lm','-lpthread','-ldl','-o',out/'regexp-differential'])
run('regexp-differential',[out/'regexp-differential'])
run('compiler-checks',['python3','-m','unittest','discover','-s','tools/asmgen','-p','test_*.py'])
print('COMPLETE',flush=True)
