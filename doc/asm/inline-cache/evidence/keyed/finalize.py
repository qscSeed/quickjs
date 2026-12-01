from pathlib import Path
import subprocess,json,hashlib,sys
sys.path.insert(0,"tools/asmgen")
from objectfile import ObjectFile
R=Path.cwd();O=R/'.obj-ic-keyed';F=R/'.obj-ic-vector'
def run(args):subprocess.run(list(map(str,args)),check=True)
for mode in ['plain','tos']:
 out=O/mode;gen=out/'gen';before=(gen/'handlers.o').read_bytes()
 run(['python3','tools/asmgen/generate.py','--check','--output-dir',gen,*(['--tos'] if mode=='tos' else [])])
 run(['ar','r',out/'libquickjs.a',gen/'handlers.o'])
 for exe,obj,extra in [('octane',F/'octane-bytecode.o',[]),('run-test262',R.parent/'quickjs-llvm-builtins/.obj-validation-20261201/run-test262.o',[]),('qjs',out/'qjs.o',[F/'plain/repl.o'])]:
  run(['clang','-rdynamic',obj,*extra,out/'libquickjs.a','-lm','-lpthread','-ldl','-o',out/exe])
 run(['clang','-rdynamic',out/'qjs.o',F/'plain/repl.o',R/'.obj-ic-initial'/mode/'libquickjs.a','-lm','-lpthread','-ldl','-o',out/'qjs-before'])
 for test in ['test_ic_keyed','test_asm_getters','test_asm_refcount']:run([out/test])
 a=ObjectFile(before);b=ObjectFile((gen/'handlers.o').read_bytes());sa=a.section('__text','.text');sb=b.section('__text','.text')
 print(mode,'native_text_unchanged',bytes(a.data[sa.offset:sa.offset+sa.size])==bytes(b.data[sb.offset:sb.offset+sb.size]),flush=True)
