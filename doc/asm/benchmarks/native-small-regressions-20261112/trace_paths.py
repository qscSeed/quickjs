#!/usr/bin/env python3
"""Annotated instruction paths, not a CPU/cycle simulator or correctness test.

Conditions describe a representative ordinary call0: no expired poll, overflow,
copied arguments, locals, captures or destructor; result is an integer and the
callee retains another owner. Every chosen branch and instruction is retained.
"""
import collections,json,re,sys,subprocess
from pathlib import Path
root=Path.cwd();sys.path.insert(0,str(root/'tools/asmgen'));from objectfile import ObjectFile
from compiler import tool
D=root/'.obj-native-small/disassembly'
def load(variant,base):
 objects={k:ObjectFile((Path(base)/p).read_bytes()) for k,p in [('root','quickjs-asm-aarch64.o'),('handlers','generated/handlers.o')]}
 code={};relocs={};symbols={}
 for kind,obj in objects.items():
  for n,(a,s) in obj.symbols.items():
   if s=='__text':symbols[n]=(kind,a)
  D.mkdir(parents=True,exist_ok=True);listing=D/(variant+'-'+kind+'.txt')
  if not listing.exists():listing.write_text(subprocess.check_output([tool('llvm-objdump','clang'),'-d','-r','--no-show-raw-insn',str(Path(base)/('quickjs-asm-aarch64.o' if kind=='root' else 'generated/handlers.o'))],text=True))
  for line in listing.read_text().splitlines():
   m=re.match(r'^\s*([0-9a-f]+):\s+(.+)$',line)
   if not m:continue
   pc=(kind,int(m[1],16));ins=m[2].strip()
   if ins.startswith('ARM64_RELOC_BRANCH26'):relocs[pc]=ins.split()[-1]
   elif re.match(r'[a-z]',ins):code[pc]=ins
 return code,relocs,symbols

def walk(bundle,start,decisions):
 code,relocs,symbols=bundle;pc=start;result=[];used=0
 for _ in range(1000):
  ins=code[pc];op=ins.split()[0];entry={'object':pc[0],'offset':pc[1],'instruction':ins};result.append(entry)
  if op in ('br','ret'):break
  conditional=op.startswith('b.') or op in ('cbz','cbnz','tbz','tbnz')
  jump=op in ('b','bl')
  if conditional:
   assert used<len(decisions),(pc,ins,'missing decision');jump=decisions[used];used+=1;entry['taken']=jump
  if jump:
   if pc in relocs:pc=symbols[relocs[pc]]
   else:pc=(pc[0],int(re.findall(r'0x([0-9a-f]+)',ins.split('<')[0])[-1],16))
  else:pc=(pc[0],pc[1]+4)
 else:raise AssertionError('unterminated trace')
 assert used==len(decisions),(used,len(decisions))
 mnemonics=collections.Counter(r['instruction'].split()[0] for r in result)
 return {'instructions':len(result),'mnemonics':dict(mnemonics),'path':result}

result={}
for v,b in [('before','.obj-reference-ir/verified/tos'),('after','.obj-native-ir/abi-final/tos')]:
 bundle=load(v,b);code,relocs,symbols=bundle
 fast=symbols['_qjs_bc_invoke_fast_call0'];call=fast
 while code[call].split()[0]!='bl':call=(call[0],call[1]+4)
 resume=(call[0],call[1]+4)
 result[v]={'entry':walk(bundle,fast,[False,False,False,True,True,True] if v=='before' else [True,False,True,True,True,True]),
  'return':walk(bundle,symbols['_qjs_bc_leave_frame'] if v=='before' else symbols['_qjs_bc_resume_native_root_exit'],[True,True,True] if v=='before' else [False,False,True]),
  'result_cleanup':walk(bundle,resume,[False,False,False,True,True] if v=='before' else [True,False,True])}
 result[v]['total']=sum(x['instructions'] for x in result[v].values() if isinstance(x,dict) and 'instructions' in x)
Path('.obj-native-small/paths.json').write_text(json.dumps(result,indent=2)+'\n')
for v,x in result.items():print(v,{k:y['instructions'] if isinstance(y,dict) else y for k,y in x.items()})
