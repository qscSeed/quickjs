from pathlib import Path
import subprocess,shutil,json,os
R=Path.cwd();O=R/'.obj-ic-proto-v2';P=O/'profile'
def run(a,**kw):
 print('RUN',*map(str,a),flush=True);return subprocess.run(list(map(str,a)),check=True,**kw)
run(['python3','tools/asmgen/generate.py','--check','--tos','--profile-generate','--output-dir',P/'gen'])
flags=['-O2','-g','-I.','-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE','-I'+str(P/'gen')]
run(['clang',*flags,'-c','quickjs-asm-aarch64.S','-o',P/'quickjs-asm-aarch64.o'])
shutil.copy2(O/'tos/libquickjs.a',P/'libquickjs.a')
run(['ar','r',P/'libquickjs.a',P/'quickjs-asm-aarch64.o',P/'gen/handlers.o'])
run(['clang','-fprofile-generate',O/'octane-bytecode.o',P/'libquickjs.a','-lm','-lpthread','-ldl','-o',P/'octane'])
with (P/'gameboy.log').open('w') as f:
 run([P/'octane','--run',R.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode','--suite','Gameboy'],stdout=f,stderr=subprocess.STDOUT,env={**os.environ,'LLVM_PROFILE_FILE':str(P/'handlers-%p.profraw')})
prof='/Library/Developer/CommandLineTools/usr/bin/llvm-profdata'
run([prof,'merge','-o',P/'handlers.profdata',*sorted(P.glob('*.profraw'))])
with (P/'counts.txt').open('w') as f:run([prof,'show','--all-functions','--counts',P/'handlers.profdata'],stdout=f)
run(['clang','-O3','-Wno-override-module','-mllvm','-enable-machine-outliner=never','-fprofile-use='+str(P/'handlers.profdata'),'-S','-emit-llvm','-x','ir',P/'gen/handlers.ll','-o',P/'profile-used.ll'])
run(['clang','-O3','-Wno-override-module','-mllvm','-enable-machine-outliner=never','-fprofile-generate','-S','-emit-llvm','-x','ir',P/'gen/handlers.ll','-o',P/'instrumented.ll'])
run(['python3',P/'analyze.py'])
