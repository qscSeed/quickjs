from pathlib import Path
import hashlib,json,struct,sys
ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT/'tools/asmgen'))
from objectfile import ObjectFile

def functions(path):
 o=ObjectFile(path.read_bytes());section=o.sections['__text']
 symbols=sorted((a,n) for n,(a,s) in o.symbols.items() if s=='__text' and n.startswith('_') and not n.startswith('_qjs_bc_exit_'))
 code=bytearray(o.data[section.offset:section.offset+section.size]);relocs={}
 # Preserve opcode/register bits while removing relocation-dependent immediates.
 masks={2:0xfc000000,3:0x9f00001f,4:0xffc003ff,5:0x9f00001f,6:0xffc003ff,8:0x9f00001f,9:0xffc003ff}
 for i in range(section.relocation_count):
  offset,info=struct.unpack_from('<iI',o.data,section.relocations+8*i);typ=info>>28
  if typ==10:continue
  if typ in masks:
   value=struct.unpack_from('<I',code,offset)[0];struct.pack_into('<I',code,offset,value&masks[typ])
  else:raise ValueError(('unexpected text relocation',path,typ))
  relocs[offset]=typ
 out={}
 for i,(a,n) in enumerate(symbols):
  end=next((v for v,_ in symbols[i+1:] if v>a),section.address+section.size)
  start=a-section.address;size=end-a
  b=bytes(code[start:start+size])
  while b.endswith((b'\x1f\x20\x03\xd5',b'\x00'*4)):b=b[:-4]
  out[n]={'address':a,'bytes':size,'normalized_bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
 return out

result={}
for kind,member in [('C','quickjs.o'),('handlers','gen/handlers.o')]:
 a=functions(ROOT/'.obj-direct/tos'/member);b=functions(ROOT/'.obj-builtin-v2/tos'/member)
 common=sorted(a.keys()&b.keys());same=[n for n in common if a[n]['sha256']==b[n]['sha256']]
 changed=[{'name':n,'old':a[n],'new':b[n]} for n in common if a[n]['sha256']!=b[n]['sha256']]
 result[kind]={'common':len(common),'same':len(same),'changed':changed,'added':sorted(b.keys()-a.keys()),
  'removed':sorted(a.keys()-b.keys()),'same_names':same}
 print(kind,'common',len(common),'same',len(same),'changed',[(r['name'],r['old']['bytes'],r['new']['bytes']) for r in changed],flush=True)
(ROOT/'.obj-crypto-diagnosis/assembly.json').write_text(json.dumps(result,indent=2)+'\n')
