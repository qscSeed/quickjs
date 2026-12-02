from pathlib import Path
import subprocess,sys,json,hashlib,os
R=Path.cwd();O=R/'.obj-elements-retained';S=R.parent/'quickjs-llvm-ic-sparse/.obj-sparse';K=R.parent/'quickjs-llvm-ic-keyed-bridge/.obj-keyed-bridge';sys.path.insert(0,'tools/asmgen');from objectfile import ObjectFile
with (O/'compiler.log').open('w') as log:subprocess.run(['python3','-m','unittest','discover','-s','tools/asmgen','-p','test_*.py'],stdout=log,stderr=subprocess.STDOUT,check=True)
proof=[];checks=[]
for mode in ['plain','tos','c']:
 D=O/mode;D.mkdir(exist_ok=True);lib=S/mode/'libquickjs.a' if mode!='c' else K/'c/libquickjs.a'
 if mode!='c':
  subprocess.run(['python3','tools/asmgen/generate.py','--check','--output-dir',str(D/'gen'),*(['--tos'] if mode=='tos' else [])],check=True)
  a=ObjectFile((S/mode/'gen-final/handlers.o').read_bytes());b=ObjectFile((D/'gen/handlers.o').read_bytes());sections=[]
  for name,x in a.sections.items():
   if name.startswith('__debug') or name.startswith('__apple'):continue
   y=b.sections[name];raw=bytes(a.data[x.offset:x.offset+x.size]);assert raw==bytes(b.data[y.offset:y.offset+y.size]),name
   reloc=bytes(a.data[x.relocations:x.relocations+x.relocation_count*8]);assert reloc==bytes(b.data[y.relocations:y.relocations+y.relocation_count*8]),name+' relocations';sections.append(dict(name=name,sha256=hashlib.sha256(raw).hexdigest()))
  assert a.symbols==b.symbols;assert (S/mode/'gen-final/quickjs-asm-generated.S.inc').read_bytes()==(D/'gen/quickjs-asm-generated.S.inc').read_bytes();proof.append(dict(mode=mode,code_data_unwind_relocations_symbols_bridges_identical=True,sections=sections));print(mode,'ACCEPTED PRODUCTION INSTRUCTIONS IDENTICAL',flush=True)
 flags=['-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL']+(['-DCONFIG_ASM_AARCH64'] if mode!='c' else [])+(['-DCONFIG_ASM_TOS_CACHE'] if mode=='tos' else [])
 for asan in ([False,True] if mode!='c' else [False]):
  exe=D/('sparse-asan' if asan else 'sparse');extra=['-O1','-fsanitize=address','-fno-omit-frame-pointer','-D__SANITIZE_ADDRESS__=1'] if asan else ['-O2'];subprocess.run(['clang',*flags,*extra,'tests/test_asm_sparse.c',str(lib),'-lm','-lpthread','-ldl','-o',str(exe)],check=True)
  for zero in ([False,True] if asan else [False]):
   env=dict(os.environ)
   if zero:env['ASAN_OPTIONS']='quarantine_size_mb=0:thread_local_quarantine_size_kb=0'
   p=subprocess.run([str(exe)],capture_output=True,text=True,env=env);checks.append(dict(mode=mode,asan=asan,zero=zero,returncode=p.returncode,stdout=p.stdout,stderr=p.stderr));assert p.returncode==0,p.stdout+p.stderr;print(mode,asan,zero,p.stdout.strip(),flush=True)
(O/'results.json').write_text(json.dumps(dict(production_proof=proof,checks=checks),indent=2)+'\n');print('RETAINED SOURCE VERIFIED',flush=True)
