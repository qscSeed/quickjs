from pathlib import Path
import subprocess,json,re,sys
sys.path.insert(0,'tools/asmgen')
from objectfile import ObjectFile
R=Path.cwd();O=R/'.obj-ic-guard-snapshot';D=O/'instructions-plain';D.mkdir(exist_ok=True)
objdump='/Library/Developer/CommandLineTools/usr/bin/llvm-objdump'
names=['qjs_bc_resume_native_property_ic_get_field2','qjs_bc_resume_native_property_ic_get_field','qjs_bc_resume_native_property_ic_get_length','qjs_asm_handler_get_field','qjs_asm_handler_get_field2','qjs_asm_handler_get_length','qjs_asm_handler_put_field','qjs_asm_handler_call2','qjs_asm_handler_return','qjs_bc_resume_native_frame_return_start','qjs_asm_handler_get_arg0','qjs_asm_handler_get_var_ref0']
all_={}
for label,root in [('parent',R/'.obj-ic-autoinit'),('current',O)]:
 path=root/'plain/gen/handlers.o';obj=ObjectFile(path.read_bytes());manifest=json.loads((root/'plain/gen/manifest.json').read_text())
 section=obj.section('__text','.text');starts=sorted(obj.symbols['_'+f['name']][0] for f in manifest['functions'])
 end=section.address+section.size
 dis=subprocess.check_output([objdump,'-d','--no-show-raw-insn',str(path)],text=True)
 instructions={int(m[1],16):m[2].strip() for line in dis.splitlines() if (m:=re.match(r'\s*([0-9a-f]+):\s+(.*)',line))}
 all_[label]={}
 for name in names:
  start=obj.symbols['_'+name][0];stop=next((x for x in starts if x>start),end)
  lines=[(pc,s) for pc,s in sorted(instructions.items()) if start<=pc<stop]
  (D/(label+'-full-'+name+'.s')).write_text('\n'.join(f'{pc-start:04x}: {s}' for pc,s in lines)+'\n')
  normalized=[]
  for pc,s in lines:
   s=s.split(';')[0].strip()
   # Compare instruction sequence and local branch displacement. External
   # relocation identities remain separately audited by the generator.
   s=re.sub(r'0x([0-9a-f]+) <[^>]+>',lambda m:'<local+'+str(int(m[1],16)-start)+'>' if start<=int(m[1],16)<stop else '<outside>',s)
   normalized.append(re.sub(r'\s+',' ',s))
  all_[label][name]=normalized
rows=[dict(name=n,parent_instructions=len(all_['parent'][n]),current_instructions=len(all_['current'][n]),same_instruction_sequence_and_local_targets=all_['parent'][n]==all_['current'][n]) for n in names]
(D/'comparison-full.json').write_text(json.dumps(rows,indent=2)+'\n');print(rows)
