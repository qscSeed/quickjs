from pathlib import Path
import json
O=Path('.obj-ic-suite-inventory');rows=json.loads((O/'workloads/results.json').read_text());out=[]
loads=('get_field','get_field2','get_length')
for r in rows:
 groups={}
 for op in (*loads,'put_field','get_array_el','get_array_el2','get_array_el3','put_array_el'):
  roots=('qjs_asm_handler_'+op,'qjs_bc_cached_'+op)
  probes=('qjs_bc_resume_keyed_probe_'+op,) if 'array_el' in op else roots
  g={'entries':sum(v for f,b in r['counts'].items() if f in roots for k,v in b.items() if k.endswith('_entry')),'probe_entries':0,'own_hits':0,'special_entries':0,'original_ir_lookup':0,'record_exits':0,'property_service_exits':0,'keyed_slow_exits':0}
  for f in probes:
   bs=r['counts'].get(f,{})
   g['probe_entries']+=sum(v for k,v in bs.items() if k.endswith('_entry'))
   g['own_hits']+=sum(v for k,v in bs.items() if k.endswith('_ic_direct_slot'))
   for key,suffix in [('record_exits','_ic_record_miss'),('original_ir_lookup','_ic_original_lookup'),('property_service_exits','_property_service'),('keyed_slow_exits','_keyed_slow')]:g[key]+=sum(v for k,v in bs.items() if k.endswith(suffix))
  bs=r['counts'].get('qjs_bc_resume_native_property_ic_'+op,{})
  g['special_entries']=sum(v for k,v in bs.items() if k.endswith('_entry'))
  g['special_original_ir_lookup']=sum(v for k,v in bs.items() if k.endswith('_original_lookup'))
  g['prototype_data']=sum(v for k,v in bs.items() if k.endswith('_prototype_field'))
  g['typed_length']=sum(v for k,v in bs.items() if k.endswith('_typed_length'))
  groups[op]=g
 named={key:sum(groups[op].get(key,0) for op in loads) for key in groups['get_field']}
 total={key:sum(g.get(key,0) for g in groups.values()) for key in groups['get_field']}
 out.append({'suite':r['suite'],'mode':r['mode'],'named':named,'total':total,'groups':groups})
(O/'summary.json').write_text(json.dumps({'scope':'Unscored inventory: setup plus exactly 2 body runs per benchmark, one fresh process per ABI; not timed-region frequencies or performance attribution','samples':out},indent=2)+'\n')
for r in out:
 n=r['named'];t=r['total'];store=r['groups']['put_field']
 print(r['suite'],r['mode'],'named',n['entries'],'own',n['own_hits'],'special',n['special_entries'],'ir_lookup',n['special_original_ir_lookup']+n['original_ir_lookup'],'keyed_probes',t['probe_entries']-n['probe_entries']-store['probe_entries'],'stores',store['entries'],'store_service',store['property_service_exits'])
