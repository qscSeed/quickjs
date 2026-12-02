"""White-box trace of a specified dense immediate-value read, not a CPU model.
Inputs: integer key tag, Array receiver, in-bounds key, non-refcounted value,
receiver refcount above one. Conditional decisions are explicit and archived.
"""
from pathlib import Path
import re,json
O=Path('.obj-elements-outline');dump='/Library/Developer/CommandLineTools/usr/bin/llvm-objdump'
def trace(path,symbol):
 s=path.read_text();m=re.search(r'^([0-9a-f]+) <_'+symbol+r'>:',s,re.M);assert m
 pc=int(m[1],16);instructions={int(m[1],16):(m[2],m[3]) for m in re.finditer(r'^\s*([0-9a-f]+):\s+(\S+)\s*([^\n]*)$',s,re.M)};rows=[]
 for _ in range(200):
  op,args=instructions[pc];target=None;taken=None
  if op=='br':rows.append(dict(address=hex(pc),opcode=op,operands=args));break
  if op=='b':taken=True
  elif op.startswith('b.'):
   predicate=op[2:];assert predicate in ['eq','ne','ls','hi','gt','le','hs','lo'],(op,args)
   taken={'eq':True,'ne':False,'ls':False,'hi':True,'gt':True,'le':False,'hs':False,'lo':True}[predicate]
  elif op in ['cbnz','cbz']:taken=op=='cbz' # entry key tag is zero
  elif op in ['tbz','tbnz']:
   assert re.search(r'\bx1, #0x3f',args),(op,args)
   taken=op=='tbz' # result tag is a nonnegative immediate
  if taken:
   target=int(re.findall(r'0x([0-9a-f]+)',args.split('<')[0])[-1],16)
  rows.append(dict(address=hex(pc),opcode=op,operands=args,branch_taken=taken));pc=target if taken else pc+4
 else:raise AssertionError('did not dispatch')
 assert rows[-1]['opcode']=='br' and any(x['opcode']=='ldp' for x in rows)
 return dict(symbol=symbol,instructions=len(rows),branches=sum(x['opcode']=='b' or x['opcode'].startswith('b.') or x['opcode'] in ['br','cbz','cbnz','tbz','tbnz'] for x in rows),unconditional_branches=sum(x['opcode']=='b' for x in rows),trace=rows)
rows={v:trace(O/v/'handlers.s','qjs_bc_cached_get_array_el') for v in ['parent','current','tos']}
(O/'dense-path.json').write_text(json.dumps(dict(scope=__doc__,variants=rows),indent=2)+'\n')
for v,x in rows.items():print(v,x['instructions'],x['branches'],x['unconditional_branches'])
