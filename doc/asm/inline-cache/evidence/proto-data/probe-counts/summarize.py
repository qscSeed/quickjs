from pathlib import Path
import json,statistics,re
O=Path('.obj-ic-proto-data-counts');rows=json.loads((O/'workloads/results.json').read_text());out=[]
for r in rows:
 groups={}
 for op in ['get_field','get_field2','get_length','put_field','get_array_el','get_array_el2','get_array_el3','put_array_el']:
  roots=['qjs_asm_handler_'+op,'qjs_bc_cached_'+op]
  entry=sum(v for f,b in r['counts'].items() if f in roots for k,v in b.items() if k.endswith('_entry'))
  probe_roots=['qjs_bc_resume_keyed_probe_'+op] if 'array_el' in op else roots
  metrics=dict(entries=entry,probe_entries=0,primary_own=0,shared_primary_own=0,shared_victim_own=0,poly_own=0,secondary=0,cold_record_exit=0,original_lookup_exit=0,keyed_slow_exit=0,property_service_exit=0)
  for f in probe_roots:
   b=r['counts'].get(f,{})
   metrics['probe_entries']+=sum(v for k,v in b.items() if k.endswith('_entry'))
   slots=[v for k,v in b.items() if k.endswith('_ic_direct_slot')]
   if slots:
    assert len(slots)==4
    for k,v in zip(['primary_own','shared_primary_own','shared_victim_own','poly_own'],slots):metrics[k]+=v
   for target,suffix in [('secondary','_ic_secondary'),('cold_record_exit','_ic_record_miss'),('original_lookup_exit','_ic_original_lookup'),('keyed_slow_exit','_keyed_slow'),('property_service_exit','_property_service')]:metrics[target]+=sum(v for k,v in b.items() if k.endswith(suffix))
  native=r['counts'].get('qjs_bc_resume_native_property_ic_'+op,{})
  for target,suffix in [('special_entry','_entry'),('special_proto_field','_prototype_data_value'),('special_getter','_getter'),('special_missing','_missing'),('special_typed_length','_typed_length'),('special_original_fallback','_original_lookup'),('special_invalidated','_invalidated_record')]:metrics[target]=sum(v for k,v in native.items() if k.endswith(suffix))
  groups[op]=metrics
 out.append(dict(round=r['round'],mode=r['mode'],suite=r['suite'],groups=groups))
summary={}
for suite in ['Gameboy','Typescript','CodeLoad','RegExp']:
 summary[suite]={}
 for mode in ['plain','tos']:
  rs=[r for r in out if r['suite']==suite and r['mode']==mode];assert len(rs)==3
  summary[suite][mode]={op:{k:dict(samples=[r['groups'][op][k] for r in rs],median=statistics.median(r['groups'][op][k] for r in rs),min=min(r['groups'][op][k] for r in rs),max=max(r['groups'][op][k] for r in rs)) for k in rs[0]['groups'][op]} for op in rs[0]['groups']}
(O/'summary.json').write_text(json.dumps(dict(scope='UNSCORED exact counters on fixed 2 runs per benchmark; setup and 21-file load included',summary=summary,samples=out),indent=2)+'\n')
for suite in summary:
 for mode in summary[suite]:
  print(suite,mode)
  for op in ['get_field','get_field2','get_length']:
   s=summary[suite][mode][op];print(op,{k:tuple(s[k]['samples']) for k in ['entries','primary_own','poly_own','special_proto_field','special_original_fallback','special_typed_length']})
