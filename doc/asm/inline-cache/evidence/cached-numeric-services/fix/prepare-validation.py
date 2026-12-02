from pathlib import Path
import subprocess,hashlib,json,sys
R=Path.cwd();O=R/'.obj-keyed-bridge';M=R.parent/'quickjs-llvm-ic-metadata/.obj-ic-metadata';sys.path.insert(0,'tools/asmgen');from objectfile import ObjectFile
rows=[]
for mode in ['plain','tos']:
 for name in ['js_asm_rt_get_key','js_asm_rt_set_key']:
  s=subprocess.check_output(['/Library/Developer/CommandLineTools/usr/bin/llvm-objdump','-d','--no-show-raw-insn','--disassemble-symbols=_'+name,str(O/mode/'quickjs.o')],text=True);(O/(mode+'-'+name+'.s')).write_text(s);assert not any(x in s for x in ['[sp','\tsp,','\tbl\t'])
 rows.append(dict(mode=mode,hot_wrapper_stack_operations=0,hot_wrapper_link_calls=0))
def text(p):
 o=ObjectFile(p.read_bytes());s=o.section('__text','.text');return bytes(o.data[s.offset:s.offset+s.size])
a=text(M/'c/quickjs.o');b=text(O/'c/quickjs.o');assert a==b
(O/'assembly-check.json').write_text(json.dumps(dict(native=rows,c_text_byte_identical=True,c_text_sha256=hashlib.sha256(a).hexdigest()),indent=2)+'\n');print('Both ABIs: hot wrappers stack-free, no BL; C text identical',flush=True)
B=R.parent/'quickjs-llvm-ic-transition/.obj-ic-noalloc'
s=(B/'validate.py').read_text().replace("out=root/'.obj-ic-noalloc'","out=root/'.obj-keyed-bridge'").replace("['plain','tos','c']","['plain','tos']");(O/'validate.py').write_text(s)
s=(B/'asan.py').read_text().replace("O=R/'.obj-ic-noalloc'","O=R/'.obj-keyed-bridge'").replace('test_ic_transitions','test_ic_keyed');(O/'asan.py').write_text(s)
V=R.parent/'quickjs-llvm-builtins/.obj-validation-20261201'
for mode in ['plain','tos']:
 subprocess.run(['clang','-rdynamic',str(V/'run-test262.o'),str(O/mode/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(O/mode/'run-test262')],check=True)
