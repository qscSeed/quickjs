from pathlib import Path
import re,json,subprocess,os,hashlib
R=Path.cwd();O=R/'.obj-ic-compact-counts';D=O/'calibration';D.mkdir(exist_ok=True)
prof=subprocess.check_output(['xcrun','--find','llvm-profdata'],text=True).strip()
def read_counts(path,mode):
 mapping=json.loads((O/mode/'mapping.json').read_text());result={}
 for chunk in path.read_text().split('\n\n'):
  lines=chunk.strip().splitlines()
  if not lines:continue
  name=lines[0];counts=[int(x) for x in lines[6:]];assert len(counts)==len(mapping[name]['blocks'])
  result[mapping[name]['function']]={b['block']:v for b,v in zip(mapping[name]['blocks'],counts)}
 return result
cases={
 'mono':('const a={x:1};function read(o){return o.x;}let sum=0;for(let i=0;i<1001;i++)sum+=read(a);if(sum!==1001)throw Error(sum);',1001,1,1000,0,0),
 'poly':('const a={x:1},b={p:0,x:1};function read(o){return o.x;}let sum=0;for(let i=0;i<1002;i++)sum+=read(i&1?b:a);if(sum!==1002)throw Error(sum);',1002,2,500,500,0),
 'mega':('const a=[{x:1},{p:0,x:1},{p:0,q:0,x:1},{p:0,q:0,r:0,x:1},{p:0,q:0,r:0,s:0,x:1},{p:0,q:0,r:0,s:0,t:0,x:1}];function read(o){return o.x;}let sum=0;for(let i=0;i<606;i++)sum+=read(a[i%6]);if(sum!==606)throw Error(sum);',606,6,0,0,600),
 'proto':('const p={x:1},a={__proto__:p};function read(o){return o.x;}let sum=0;for(let i=0;i<1001;i++)sum+=read(a);if(sum!==1001)throw Error(sum);',1001,1,0,0,0),
 'getter':('const p={get x(){return 1;}},a={__proto__:p};function read(o){return o.x;}let sum=0;for(let i=0;i<1001;i++)sum+=read(a);if(sum!==1001)throw Error(sum);',1001,1,0,0,0),
 'store':('const a={x:0};function put(o,v){o.x=v;}for(let i=0;i<1001;i++)put(a,i);if(a.x!==1000)throw Error(a.x);',1001,0,1000,0,0),
 'keyed':('const a={x:1};function read(o,k){return o[k];}let sum=0;for(let i=0;i<1001;i++)sum+=read(a,"x");if(sum!==1001)throw Error(sum);',1001,0,1000,0,0),
 'dense':('const a=[1,2];function read(o){return o[0];}let sum=0;for(let i=0;i<1001;i++)sum+=read(a);if(sum!==1001)throw Error(sum);',1001,0,0,0,0),
}
rows=[]
for mode in ['plain','tos']:
 for case,(source,entries,misses,primary,poly,shared) in cases.items():
  base=D/(mode+'-'+case);js=base.with_suffix('.js');js.write_text(source)
  raw=base.with_suffix('.profraw');data=base.with_suffix('.profdata');text=base.with_suffix('.txt')
  run=subprocess.run([O/mode/'qjs',js],capture_output=True,text=True,env={**os.environ,'LLVM_PROFILE_FILE':str(raw.resolve())});assert run.returncode==0,run.stderr
  subprocess.run([prof,'merge','-o',str(data),str(raw)],check=True)
  with text.open('w') as f:subprocess.run([prof,'show','--all-functions','--counts','--text',str(data)],stdout=f,check=True)
  counts=read_counts(text,mode)
  opcode='put_field' if case=='store' else 'get_array_el' if case in ('keyed','dense') else 'get_field'
  if case=='keyed':roots=['qjs_bc_resume_keyed_probe_get_array_el']
  else:roots=['qjs_asm_handler_'+opcode,*(['qjs_bc_cached_'+opcode] if mode=='tos' else [])]
  total={}
  for root in roots:
   for block,value in counts[root].items():
    suffix=re.sub(r'^b[0-9]+_','',block);total[suffix]=total.get(suffix,0)+value
  actual=dict(entries=total.get('entry',0),misses=total.get('ic_record_miss',0),own_total=total.get('ic_direct_slot',0)+total.get('ic_compact_primary',0))
  # Direct-slot blocks are declared in creation order: primary, shared primary,
  # shared victim, polymorphic. Read their independent counter values.
  slots=[[v for b,v in counts[root].items() if b.endswith('_ic_direct_slot')] for root in roots]
  if case=='dense':assert actual['entries']==entries and not any(v for f,b in counts.items() if 'keyed_probe_' in f for v in b.values())
  else:
   assert all(len(x)==4 for x in slots)
   actual.update(primary=sum(x[0] for x in slots)+total.get('ic_compact_primary',0),poly=sum(x[3] for x in slots),shared=sum(x[1]+x[2] for x in slots))
   assert (actual['entries'],actual['misses'],actual['primary'],actual['poly'],actual['shared'])==(entries,misses,primary,poly,shared),(mode,case,actual)
  compact=total.get('ic_compact_primary',0)
  assert compact=={'mono':1000,'poly':500,'store':1000}.get(case,0),(mode,case,compact)
  actual['compact_primary']=compact
  if case=='store':assert total.get('property_service',0)==1
  if case=='keyed':assert total.get('keyed_slow',0)==1
  if case in ('proto','getter'):
   special=sum(v for f,b in counts.items() if 'native_property_ic_get_field' in f for k,v in b.items() if k.endswith('_entry'));assert special==1000
   actual['special']=special
  row=dict(mode=mode,case=case,actual=actual,counters=counts,raw_sha256=hashlib.sha256(raw.read_bytes()).hexdigest());rows.append(row)
  (D/'results.json').write_text(json.dumps(rows,indent=2)+'\n');print(mode,case,actual,'PASS',flush=True)
