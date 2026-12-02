from pathlib import Path
import subprocess,shutil,os,json,hashlib
R=Path.cwd();O=R/'.obj-ic-metadata/profile/tos';G=O/'gen';O.mkdir(parents=True,exist_ok=True)
def run(a,**kw):print('RUN',' '.join(map(str,a)),flush=True);return subprocess.run(list(map(str,a)),check=True,**kw)
run(['python3','tools/asmgen/generate.py','--check','--output-dir',G,'--tos','--profile-generate'])
shutil.copy2(R/'.obj-ic-metadata/tos/libquickjs.a',O/'libquickjs.a');run(['ar','r',O/'libquickjs.a',G/'handlers.o'])
run(['clang','-fprofile-generate',R.parent/'quickjs-llvm-ic/.obj-ic-keyed/tos/qjs.o',R.parent/'quickjs-llvm-ic/.obj-ic-vector/plain/repl.o',O/'libquickjs.a','-lm','-lpthread','-ldl','-o',O/'qjs'])
js=O/'workload.js';js.write_text('''let o={a:1,b:2},p={inherited:3,get value(){return this.a+4;}},v=Object.create(p);v.a=5;
let a=[1,2,3],t=new Uint8Array(3),keys=['a','b'];let sum=0;
function read(o,k){return o[k];}function write(o,k,v){o[k]=v;}function method(o,k){return o[k]();}function compound(o,k){return o[k]+=1;}
let m={a:0,f(){return 7;}};
for(let i=0;i<20000;i++){sum+=read(o,keys[i&1])+read(v,'inherited')+read(v,'value');write(o,'a',1);compound(m,'a');sum+=method(m,'f');a[i%3]=i;t[i%3]=i;}
let d={};for(let j=0;j<4;j++)d['dynamic'+j]=7;for(let i=0;i<20000;i++){if(read(d,'dynamic'+(i&3))!==7)throw Error('fresh key');}
function create(v,k){let o={};o.x=v;o[k]=v+1;o.z={value:v};return o;}
for(let i=0;i<4000;i++){let q=create(i,'y');if(q.x!==i||q.y!==i+1||q.z.value!==i)throw Error('transition');}
if(sum!==410000||m.a!==20000)throw Error('profile semantic mismatch '+sum);
''')
raw=O/'keyed.profraw';run([O/'qjs',js],env={**os.environ,'LLVM_PROFILE_FILE':str(raw)})
profdata=subprocess.check_output(['xcrun','--find','llvm-profdata'],text=True).strip()
run([profdata,'merge','-o',O/'keyed.profdata',raw]);run([profdata,'show','--counts',O/'keyed.profdata'],stdout=(O/'counts.txt').open('w'))
run(['python3','tools/asmgen/generate.py','--check','--output-dir',O/'use','--tos','--profile-use',O/'keyed.profdata'])
shutil.copy2(R/'.obj-ic-metadata/tos/libquickjs.a',O/'libquickjs-use.a');run(['ar','r',O/'libquickjs-use.a',O/'use/handlers.o'])
run(['clang',R.parent/'quickjs-llvm-ic/.obj-ic-keyed/tos/qjs.o',R.parent/'quickjs-llvm-ic/.obj-ic-vector/plain/repl.o',O/'libquickjs-use.a','-lm','-lpthread','-ldl','-o',O/'qjs-use']);run([O/'qjs-use',js])
print('STANDARD PROFILE TRAIN/MERGE/USE SEMANTICS PASS',flush=True)
