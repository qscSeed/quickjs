from pathlib import Path
import re,json,hashlib,subprocess,shutil,sys
R=Path.cwd();O=R/'.obj-ic-suite-inventory';sys.path.insert(0,str(R/'tools/asmgen'))
from objectfile import ObjectFile,fix_root_cfi
from audit import audit_object
modes=sys.argv[1:] or ['plain','tos']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for mode in modes:
 B=R/'.obj-ic-shrink'/mode;G=R/'.obj-ic-autoinit'/mode/'gen';D=O/mode;D.mkdir(exist_ok=True)
 M=json.loads((G/'manifest.json').read_text());contract=json.loads((R/'tools/asmgen/contract.json').read_text())
 text=(G/'handlers.ll').read_text();selected={f['name'] for f in M['functions'] if f.get('frame_feedback') or re.fullmatch(r'qjs_(?:asm_handler|bc_cached)_(?:get_array_el[23]?|put_array_el)',f['name']) or re.fullmatch(r'qjs_bc_resume_native_property_ic_\w+',f['name'])}
 mapping={};globals_=[]
 def function(match):
  head,name,body=match.group(1),match.group(2),match.group(3)
  if name not in selected:return match.group(0)
  blocks=list(re.finditer(r'^(b\d+_\w+):\n',body,re.M));assert blocks
  number=len(mapping);symbol='__qjs_ic_probe_name_'+str(number);profile='qjs_ic_probe.'+name
  globals_.append('@'+symbol+' = private constant ['+str(len(profile)+1)+' x i8] c"'+profile+'\\00"')
  ic_probe=any('ic_direct_slot' in b.group(1) for b in blocks)
  def pick(b):
   label=b.group(1)
   if ic_probe:return bool(re.search(r'_(entry|ic_object|ic_original_lookup|ic_record_miss|ic_secondary|ic_shared_megamorphic|ic_polymorphic|ic_direct_slot|ic_other_handler|ic_original_store|property_service|keyed_slow)$',label))
   return 'native_property_ic_' in name or label.endswith('_entry')
  counter_count=sum(pick(b) for b in blocks)
  rows=[];parts=[]
  for index,b in enumerate(blocks):
   end=blocks[index+1].start() if index+1<len(blocks) else len(body)
   contents=body[b.end():end];lines=contents.splitlines(keepends=True);at=0
   while at<len(lines) and re.match(r'    %\S+ = phi ',lines[at]):at+=1
   if pick(b):
    lines.insert(at,'    call void @llvm.instrprof.increment(ptr @'+symbol+', i64 0, i32 '+str(counter_count)+', i32 '+str(len(rows))+')\n')
    rows.append(dict(index=len(rows),block=b.group(1),terminator=[l.strip() for l in contents.splitlines() if l.strip().startswith(('br ','unreachable'))]))
   parts.append(b.group(0)+''.join(lines))
  mapping[profile]=dict(function=name,blocks=rows)
  return head+''.join(parts)+'}\n'
 text=re.sub(r'^(define[^\n]* @([\w]+)\([^\n]*\{\n)(.*?)^}\n',function,text,flags=re.M|re.S)
 assert len(mapping)==len(selected),(len(mapping),len(selected))
 text=text.replace('declare void @llvm.sideeffect()','declare void @llvm.instrprof.increment(ptr, i64, i32, i32)\n'+'\n'.join(globals_)+'\ndeclare void @llvm.sideeffect()')
 ll=D/'handlers.ll';objpath=D/'handlers.o';ll.write_text(text)
 command=['clang','-target',M['target'],'-O3','-Wno-override-module','-mllvm','-enable-machine-outliner=never','-fprofile-instr-generate','-c','-x','ir',str(ll),'-o',str(objpath)]
 subprocess.run(command,check=True)
 obj=ObjectFile(objpath.read_bytes());cfi=fix_root_cfi(obj,len(M['functions']),contract['handler_abi']['root_frame']);objpath.write_bytes(obj.data)
 audit=audit_object(objpath,M['functions'],'/Library/Developer/CommandLineTools/usr/bin/llvm-objdump',True)
 (D/'mapping.json').write_text(json.dumps(mapping,indent=2)+'\n')
 (D/'build.json').write_text(json.dumps(dict(scope='UNSCORED explicit block counters; no inferred counts',baseline='retained db57c0d; unchanged native handlers',command=command,source_ir_sha256=sha(G/'handlers.ll'),diagnostic_ir_sha256=sha(ll),object_sha256=sha(objpath),cfi=cfi,audit=audit),indent=2)+'\n')
 shutil.copy2(B/'libquickjs.a',D/'libquickjs.a');subprocess.run(['ar','r',str(D/'libquickjs.a'),str(objpath)],check=True)
 for exe,object_,extra in [('qjs',R/'.obj-ic-keyed'/mode/'qjs.o',[R/'.obj-ic-vector/plain/repl.o']),('octane',R/'.obj-ic-vector/octane-bytecode.o',[])]:
  subprocess.run(['clang','-fprofile-instr-generate',str(object_),*map(str,extra),str(D/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(D/exe)],check=True)
 print(mode,'manual block counters',len(mapping),'PASS',audit,flush=True)
