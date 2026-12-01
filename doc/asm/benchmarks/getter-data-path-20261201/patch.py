"""Size-preserving diagnostic ablation, never applied to production images.

Restore the two-instruction ordinary-property test. Accessors in these patched
handlers use the existing C lookup path, which Gameboy's counted work never
enters. No function, data section, or existing instruction is moved.
"""
from pathlib import Path
import hashlib,json,re,shutil,struct,subprocess
ROOT=Path(__file__).resolve().parents[4];OUT=ROOT/'.obj-getter-diagnosis'
def run(*args,**kw):return subprocess.run(list(map(str,args)),cwd=ROOT,check=True,**kw)
def text_section(data):
 pos=32
 for _ in range(struct.unpack_from('<I',data,16)[0]):
  cmd,size=struct.unpack_from('<II',data,pos)
  if cmd==0x19:
   for i in range(struct.unpack_from('<I',data,pos+64)[0]):
    p=pos+72+80*i
    if data[p:p+16].split(b'\0')[0]==b'__text':
     addr,n,off=struct.unpack_from('<QQI',data,p+32);return addr,n,off
  pos+=size
 raise ValueError('missing text')
def sign(v,bits):return v-(1<<bits) if v>>(bits-1) else v
def patch(source,target):
 original=source.read_bytes();data=bytearray(original);addr,size,off=text_section(data)
 out=run('xcrun','llvm-nm','-n','--defined-only',source,capture_output=True,text=True).stdout
 symbols=[]
 for line in out.splitlines():
  fields=line.split()
  if len(fields)==3 and fields[1] in ['T','t'] and not fields[2].startswith('_qjs_bc_exit_'):symbols.append((int(fields[0],16),fields[2]))
 symbols.sort();changes=[]
 targets=[(a,n) for a,n in symbols if re.fullmatch(r'_(?:qjs_asm_handler_|qjs_bc_cached_|qjs_bc_resume_extended_(?:plain_|cached_))get_field2?',n)]
 def word(a):return struct.unpack_from('<I',data,off+a-addr)[0]
 def put(a,w):struct.pack_into('<I',data,off+a-addr,w)
 for start,name in targets:
  end=min(a for a,n in symbols if a>start)
  s=run('xcrun','llvm-objdump','-d','--no-show-raw-insn','--start-address='+hex(start),'--stop-address='+hex(end),source,capture_output=True,text=True).stdout
  instructions={}
  for line in s.splitlines():
   m=re.match(r'^\s*([0-9a-f]+):\s+(.+)$',line)
   if m:instructions[int(m[1],16)]=m[2].split(';')[0].strip()
  found=[]
  for pc,ins in instructions.items():
   m=re.fullmatch(r'and\s+w(\d+),\s*w(\d+),\s*#0xc0000000',ins)
   if not m:continue
   dst,flags=map(int,m.groups());nexts=[instructions.get(pc+i*4,'') for i in range(1,5)]
   if not re.match(r'mov\s+w\d+,\s*#(?:0x40000000|1073741824)',nexts[0]):continue
   if not nexts[1].startswith('cmp') or not nexts[2].startswith('b.eq') or not re.match(r'cbnz\s+w'+str(dst)+r',',nexts[3]):continue
   found.append((pc,dst,flags))
  assert len(found)==1,(name,found)
  pc,dst,flags=found[0];prior=instructions.get(pc-4,'')
  assert prior.startswith(('brk','br ','ret','b\t','b ')),(name,'fallthrough',prior)
  incoming=[]
  for at in range(start,end,4):
   w=word(at)
   if w&0xff000010==0x54000000:
    imm=sign((w>>5)&0x7ffff,19)
    if at+imm*4==pc:
     put(at,(w&~(0x7ffff<<5))|(((imm+3)&0x7ffff)<<5));incoming.append(at)
   elif w&0xfc000000==0x14000000:
    imm=sign(w&0x3ffffff,26)
    if at+imm*4==pc:
     put(at,(w&0xfc000000)|((imm+3)&0x3ffffff));incoming.append(at)
  assert incoming,(name,'no incoming edges')
  # UBFM Wd,Wn,#30,#31 is the canonical LSR Wd,Wn,#30 encoding.
  put(pc+12,0x53000000|(30<<16)|(31<<10)|(flags<<5)|dst)
  changes.append(dict(function=name,classifier=pc,redirected=incoming,lsr_address=pc+12,cbnz_address=pc+16))
 target.parent.mkdir(exist_ok=True);shutil.copy2(source,target);target.write_bytes(data)
 run('codesign','--force','--sign','-','--timestamp=none',target,capture_output=True)
 signed=target.read_bytes();assert text_section(signed)==(addr,size,off)
 changed_words=[addr+i for i in range(0,size,4) if original[off+i:off+i+4]!=signed[off+i:off+i+4]]
 assert set(changed_words)=={a for x in changes for a in [x['lsr_address'],*x['redirected']]}
 # Verify the executable addresses as well as the decoded patched instruction.
 nm=run('xcrun','llvm-nm','-n','--defined-only',target,capture_output=True,text=True).stdout;assert nm==out
 for x in changes:
  s=run('xcrun','llvm-objdump','-d','--no-show-raw-insn','--start-address='+hex(x['lsr_address']),'--stop-address='+hex(x['cbnz_address']+4),target,capture_output=True,text=True).stdout
  assert re.search(r'lsr\s+w\d+,\s*w\d+,\s*#(?:30|0x1e)',s),s
 return dict(source=str(source),target=str(target),source_sha256=hashlib.sha256(original).hexdigest(),sha256=hashlib.sha256(signed).hexdigest(),changes=changes,changed_text_words=changed_words,identical_symbol_table=True)
results={}
for mode in ['plain','tos']:
 results[mode]={}
 for binary in ['candidate','qjs']:
  result=patch(ROOT/'.obj-getter-v2'/mode/binary,OUT/(mode+'-patched')/binary);results[mode][binary]=result
  print('PATCHED',mode,binary,len(result['changes']),flush=True)
 run(OUT/(mode+'-patched')/'qjs','--std','tests/test_asm_getters.js')
 run(OUT/(mode+'-patched')/'qjs','--std','tests/test_asm_codegen.js')
(OUT/'patch-proof.json').write_text(json.dumps(results,indent=2)+'\n')
