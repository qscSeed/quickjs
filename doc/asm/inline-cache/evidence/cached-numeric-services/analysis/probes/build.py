from pathlib import Path
import re,json,hashlib,subprocess,shutil,sys
R=Path.cwd();O=R/'.obj-cache-cause/probes';M=R.parent/'quickjs-llvm-ic-metadata/.obj-ic-metadata';P=R.parent/'quickjs-llvm-ic';sys.path.insert(0,str(R/'tools/asmgen'))
from objectfile import ObjectFile,fix_root_cfi
from audit import audit_object
G=M/'tos/gen';manifest=json.loads((G/'manifest.json').read_text());contract=json.loads((R/'tools/asmgen/contract.json').read_text());text=(G/'handlers.ll').read_text();selected={f['name'] for f in manifest['functions'] if f.get('frame_feedback') or re.fullmatch(r'qjs_(?:asm_handler|bc_cached)_(?:get_field2?|get_length|get_array_el[23]?|put_field|put_array_el)',f['name']) or re.fullmatch(r'qjs_bc_resume_keyed_\w+',f['name'])};mapping={};globals_=[]
def function(m):
 head,name,body=m.groups()
 if name not in selected:return m[0]
 blocks=list(re.finditer(r'^(b\d+_\w+):\n',body,re.M));assert blocks,name;symbol='cause_name_'+str(len(mapping));profile='cause.'+name;pick=lambda b:bool(re.search(r'_(entry|ic_primitive|ic_record_miss|ic_direct_slot|ic_other_handler|keyed_slow|property_service|ic_original_lookup)$',b[1]));counter_count=sum(pick(b) for b in blocks);assert counter_count;globals_.append('@'+symbol+' = private constant ['+str(len(profile)+1)+' x i8] c"'+profile+'\\00"');out=[];rows=[]
 for n,b in enumerate(blocks):
  stop=blocks[n+1].start() if n+1<len(blocks) else len(body);lines=body[b.end():stop].splitlines(keepends=True);at=0
  while at<len(lines) and re.match(r'    %\S+ = phi ',lines[at]):at+=1
  if pick(b):
   lines.insert(at,'    call void @llvm.instrprof.increment(ptr @'+symbol+', i64 0, i32 '+str(counter_count)+', i32 '+str(len(rows))+')\n');rows.append(dict(index=len(rows),block=b[1]))
  out.append(b[0]+''.join(lines))
 mapping[profile]=dict(function=name,blocks=rows);return head+''.join(out)+'}\n'
text=re.sub(r'^(define[^\n]* @([\w]+)\([^\n]*\{\n)(.*?)^}\n',function,text,flags=re.M|re.S);assert len(mapping)==len(selected);text=text.replace('declare void @llvm.sideeffect()','declare void @llvm.instrprof.increment(ptr, i64, i32, i32)\n'+'\n'.join(globals_)+'\ndeclare void @llvm.sideeffect()');ll=O/'handlers.ll';obj=O/'handlers.o';ll.write_text(text);subprocess.run(['clang','-target',manifest['target'],'-O3','-Wno-override-module','-mllvm','-enable-machine-outliner=never','-fprofile-instr-generate','-c','-x','ir',str(ll),'-o',str(obj)],check=True);f=ObjectFile(obj.read_bytes());cfi=fix_root_cfi(f,len(manifest['functions']),contract['handler_abi']['root_frame']);obj.write_bytes(f.data);audit=audit_object(obj,manifest['functions'],'/Library/Developer/CommandLineTools/usr/bin/llvm-objdump',True)
(O/'mapping.json').write_text(json.dumps(mapping,indent=2)+'\n');(O/'build.json').write_text(json.dumps(dict(scope='UNSCORED explicit selected typed block counters, no inferred function/edge counts',source_ir_sha256=hashlib.sha256((G/'handlers.ll').read_bytes()).hexdigest(),object_sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),cfi=cfi,audit=audit),indent=2)+'\n');shutil.copy2(R/'.obj-cache-cause/bridges/parent/libquickjs.a',O/'libquickjs.a');subprocess.run(['ar','r',str(O/'libquickjs.a'),str(obj)],check=True)
s=(P/'.obj-ic-shape-work/fixed-driver.c').read_text().replace('extern void qjs_ic_work_checkpoint(void);','extern void qjs_ic_work_checkpoint(void);\nextern void __llvm_profile_reset_counters(void);').replace('    qjs_ic_work_checkpoint();','    qjs_ic_work_checkpoint();__llvm_profile_reset_counters();');(O/'driver.c').write_text(s);subprocess.run(['clang','-O2','-I.','-c',str(O/'driver.c'),'-o',str(O/'driver.o')],check=True);subprocess.run(['clang','-fprofile-instr-generate',str(O/'driver.o'),str(O/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(O/'fixed-octane')],check=True);print('EXPLICIT PROBE COUNTER BUILD AND ROOT/OBJECT AUDIT PASS',len(mapping),flush=True)
