from pathlib import Path
import os,subprocess,json
R=Path.cwd();O=R/'.obj-ic-poly-probe';D=O/'positions';prof=subprocess.check_output(['xcrun','--find','llvm-profdata'],text=True).strip();out=[]
for mode in ('plain','tos'):
 B=D/mode;mapping=json.loads((B/'mapping.json').read_text());raw=B/'Splay.profraw';data=B/'Splay.profdata';txt=B/'Splay.txt'
 p=subprocess.run([str(B/'fixed-octane'),'--run',str(R/'.obj-ic-vector/plain/bytecode'),'--suite','Splay'],capture_output=True,text=True,timeout=180,env={**os.environ,'LLVM_PROFILE_FILE':str(raw)})
 (B/'Splay.log').write_text(p.stdout+p.stderr);assert p.returncode==0 and 'bytecode_files_loaded=21 source_files_loaded=0' in p.stderr
 subprocess.run([prof,'merge','-o',str(data),str(raw)],check=True)
 with txt.open('w') as f:subprocess.run([prof,'show','--all-functions','--counts','--text',str(data)],check=True,stdout=f)
 counts={}
 for chunk in txt.read_text().split('\n\n'):
  lines=chunk.strip().splitlines()
  if not lines:continue
  m=mapping[lines[0]];values=[int(x) for x in lines[6:]];assert len(values)==len(m['blocks'])
  counts[m['function']]={b['block']:v for b,v in zip(m['blocks'],values)}
 slots=[json.loads(l[7:]) for l in p.stderr.splitlines() if l.startswith('ICSLOT ')]
 groups={}
 for op in ('get_field','get_field2','get_length','put_field'):
  funcs=['qjs_asm_handler_'+op]+(['qjs_bc_cached_'+op] if mode=='tos' else [])
  blocks=[counts.get(f,{}) for f in funcs];suf=lambda ending:sum(v for bs in blocks for k,v in bs.items() if k.endswith('_'+ending))
  direct=[[v for k,v in bs.items() if k.endswith('_ic_direct_slot')] for bs in blocks];assert all(len(x)==4 for x in direct),direct
  groups[op]=dict(entries=suf('entry'),primary_own=sum(x[0] for x in direct),poly_own=sum(x[3] for x in direct),shared_own=sum(x[1]+x[2] for x in direct),miss=suf('ic_record_miss'),poly_probes=suf('ic_polymorphic'),special=suf('ic_other_handler'),original_lookup=suf('ic_original_lookup'))
 for op,group in groups.items():
  funcs=['qjs_asm_handler_'+op]+(['qjs_bc_cached_'+op] if mode=='tos' else [])
  group['poly_own_by_index']=[sum(counts.get(f,{}).get('own_hit_'+str(p),0) for f in funcs) for p in (1,2,3)]
  assert sum(group['poly_own_by_index'])==group['poly_own'],group
 r=dict(mode=mode,groups=groups,counts=counts,slots=slots);out.append(r)
 print(mode,groups,flush=True)
 assert sum(x['calls'] for x in slots)==300
 (O/'position-results.json').write_text(json.dumps(out,indent=2)+'\n')
print('BLOCKS PASS')
