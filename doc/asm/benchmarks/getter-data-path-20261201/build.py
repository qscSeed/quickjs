from pathlib import Path
import hashlib,json,re,shutil,subprocess,sys
ROOT=Path(__file__).resolve().parents[4];OUT=ROOT/'.obj-getter-diagnosis';SRC=ROOT.parent/'quickjs-ic-bench/octane';BC=ROOT.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode'
sys.path.insert(0,str(ROOT/'tools/asmgen'));from objectfile import ObjectFile,fix_root_cfi
from audit import audit_object
contract=json.loads((ROOT/'tools/asmgen/contract.json').read_text())
def run(*args,**kw):return subprocess.run(list(map(str,args)),cwd=ROOT,check=True,**kw)
# Only the driver changes. Every workload function remains original bytecode.
for n in [0,1,12]:
 src=OUT/('source-'+str(n));src.mkdir(exist_ok=True)
 for p in SRC.glob('*.js'):
  if p.name!='run.js' and not (src/p.name).exists():(src/p.name).symlink_to(p)
 s=(SRC/'run.js').read_text().replace('BenchmarkSuite.config.doDeterministic = undefined;',f"BenchmarkSuite.config.doDeterministic = true;\n(function(s){{s.benchmarks[0].deterministicIterations={n};s.benchmarks[0].minIterations=0;}})(BenchmarkSuite.suites.filter(function(s){{return s.name==='Gameboy';}})[0]);")
 s+='\nprint("GAMEBOY_PHASES "+JSON.stringify(BenchmarkSuite.suites[0].results.map(function(r){return [r.benchmark.name,r.time]})));\n'
 (src/'run.js').write_text(s);built=OUT/('compiled-'+str(n));built.mkdir(exist_ok=True);run(ROOT/'.obj-getter-v2/tos/candidate','--compile',src,built,stdout=subprocess.DEVNULL)
 target=OUT/('bytecode-'+str(n));target.mkdir(exist_ok=True)
 for p in BC.glob('*.qbc'):
  q=target/p.name
  if p.name=='run.js.qbc':shutil.copy2(built/p.name,q)
  elif not q.exists():q.symlink_to(p)

def build(mode,kind):
 base=ROOT/'.obj-getter-v2'/mode;p=OUT/(mode+'-'+kind);p.mkdir(exist_ok=True)
 manifest=json.loads((base/'gen/manifest.json').read_text());ir=(base/'gen/handlers.ll').read_text();labels=[]
 if kind=='split':
  # llvm.sideeffect emits no machine instruction. It keeps the uncommon
  # property-type check behind the ordinary-property guard, as our existing
  # JS-call classification already does for its uncommon callable classes.
  ir,n=re.subn(r'^(b\d+_accessor:)\n',r'\1\n    call void @llvm.sideeffect()\n',ir,flags=re.M)
  assert n==(10 if mode=='tos' else 5),n
 else:
  def instrument(m):
   name=m[1];body=m[0];insert={}
   def add(label,kind):
    i=len(labels);labels.append(dict(function=name,kind=kind));insert.setdefault(label,[]).extend([
     f'    %diag_ptr_{i} = getelementptr [64 x i64], ptr @__profc_getter_diagnosis_counts, i64 0, i64 {i}',
     f'    %diag_old_{i} = load volatile i64, ptr %diag_ptr_{i}, align 8',
     f'    %diag_new_{i} = add i64 %diag_old_{i}, 1',
     f'    store volatile i64 %diag_new_{i}, ptr %diag_ptr_{i}, align 8'])
   if re.fullmatch('qjs_bc_resume_native_property_getter_(get_field|get_field2|get_length)',name):add('b0_entry','getter_invocations')
   elif re.search(r'(?:cached_|plain_|handler_)(get_field2?|get_length)$',name):
    match=re.search(r'^(b\d+_value):$',body,re.M)
    if match:add(match[1],'ordinary_property_hits')
    if name.endswith('get_length'):
     k=body.index('@js_asm_typed_array_length_code')
     hit=re.search(r'br i1 .*?label %(\w+),',body[k:]);assert hit
     add(hit[1],'intrinsic_typed_length_hits')
   for label,extra in insert.items():body=body.replace(label+':\n',label+':\n'+'\n'.join(extra)+'\n')
   return body
  ir=re.sub(r'^define hidden void @(\w+)\(.*?^}',instrument,ir,flags=re.M|re.S)
  assert len(labels)==(15 if mode=='tos' else 9),len(labels)
  ir+='\n@__profc_getter_diagnosis_counts = hidden global [64 x i64] zeroinitializer, align 8\n';(p/'labels.json').write_text(json.dumps(labels,indent=2)+'\n')
 (p/'handlers.ll').write_text(ir)
 cmd=manifest['command'][:];a=cmd.index('-c');cmd=cmd[:a]+['-c','-x','ir',str(p/'handlers.ll'),'-o',str(p/'handlers.o')];run(*cmd)
 obj=ObjectFile((p/'handlers.o').read_bytes());cfi=fix_root_cfi(obj,len(manifest['functions']),contract['handler_abi']['root_frame']);(p/'handlers.o').write_bytes(obj.data)
 audit=audit_object(p/'handlers.o',manifest['functions'],run('xcrun','--find','llvm-objdump',capture_output=True,text=True).stdout.strip(),kind=='counts');(p/'audit.json').write_text(json.dumps(dict(cfi=cfi,audit=audit),indent=2)+'\n')
 shutil.copy2(base/'libquickjs.a',p/'libquickjs.a');run('ar','r',p/'libquickjs.a',p/'handlers.o')
 extra=[]
 if kind=='counts':
  (p/'dump.c').write_text('#include <stdint.h>\n#include <stdio.h>\nextern uint64_t __profc_getter_diagnosis_counts[64];\n__attribute__((destructor)) static void dump(void){for(int i=0;i<'+str(len(labels))+';i++)fprintf(stderr,"GETTER_DIAG %d %llu\\n",i,(unsigned long long)__profc_getter_diagnosis_counts[i]);}\n')
  run('clang','-O2','-c',p/'dump.c','-o',p/'dump.o');extra=[p/'dump.o']
 run('clang','-O2','-I.','tools/octane-bytecode.c',*extra,p/'libquickjs.a','-lm','-lpthread','-ldl','-o',p/'candidate')
 print('BUILT',mode,kind,flush=True)
for mode in ['plain','tos']:
 build(mode,'split');build(mode,'counts')
