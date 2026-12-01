from pathlib import Path
import re,json,hashlib
O=Path.cwd()/'.obj-ic-proto-v2/profile';inst=(O/'instrumented.ll').read_text();counts=(O/'counts.txt').read_text();entries={}
for kind in ['cached_get_field','cached_get_field2','cached_get_length','resume_extended_cached_get_field','resume_extended_cached_get_length','resume_native_property_ic_get_field','resume_native_property_ic_get_length']:
 name='qjs_bc_'+kind;pattern=r'^define [^\n]* @'+name+r'\([^\n]*\{.*?^}'
 text=re.search(pattern,inst,re.M|re.S)[0];record=re.search(r'^  '+name+r':\n    Hash: (\S+)\n    Counters: (\d+)\n    Block counts: \[([^\]]*)\]',counts,re.M);assert record
 values=list(map(int,record[3].split(', ')));assert len(values)==int(record[2]);rows=[];block='entry'
 for line in text.splitlines():
  if re.match(r'^\w[^ ]*:',line):block=line.split(':')[0]
  if '__profc_'+name not in line:continue
  if 'phi ptr' in line:
   for pointer,pred in re.findall(r'\[ ([^\]]*), %([^\]]*) \]',line):
    if '__profc_'+name not in pointer:continue
    m=re.search(r'@__profc_'+name+r', i64 (\d+)',pointer);index=int(m[1])//8 if m else 0
    rows.append(dict(block=block,predecessor=pred,counter=index,count=values[index]))
  elif 'load i64' in line:
   m=re.search(r'@__profc_'+name+r', i64 (\d+)',line);index=int(m[1])//8 if m else 0
   rows.append(dict(block=block,counter=index,count=values[index]))
 entries[name]=dict(cfg_hash=record[1],raw_counters=values,counter_sites=rows)
 (O/(kind+'-instrumented.ll')).write_text(text+'\n')
(O/'counter-sites.json').write_text(json.dumps(entries,indent=2)+'\n')
# These are direct executed exit/critical-edge counters, not function-entry
# estimates or ratios of independently scaled LLVM branch weights.
e=entries['qjs_bc_cached_get_field'];sites=e['counter_sites']
def site(index,block,pred=None):
 a=[s for s in sites if s['counter']==index and s['block']==block and s.get('predecessor')==pred];assert a,(index,block,pred)
 return e['raw_counters'][index]
partition={
 'own_primary':site(15,'commit_2'),
 'own_secondary':site(18,'b20_ic_direct_slot'),
 'special_primary':site(16,'b13_guard_ok'),
 'special_secondary':site(19,'b22_guard_ok'),
 'mega_fallback':site(12,'b3_ic_original_lookup.sink.split','b9_ic_secondary'),
 'cold_feedback_null':site(7,'b4_ic_record_miss','b5_guard_ok'),
 'cold_other_state':site(10,'b4_ic_record_miss','b9_ic_secondary'),
 'cold_polymorphic_miss':site(17,'b4_ic_record_miss','b16_ic_poly_loop.b16_ic_poly_loop.b4_ic_record_miss_crit_edge_crit_edge'),
}
text=(O/'cached_get_field-instrumented.ll').read_text();assert 'i8 3, label %b3_ic_original_lookup' in text
assert all(s['count']==0 for s in sites if s['counter'] in [4,5,8,9,11,14])
total=sum(partition.values());out=dict(scope='one diagnostic cached Gameboy execution, instrumented handlers only; not timing data',get_field_exit_counts=partition,get_field_total=total,get_field_percentages={k:100*v/total for k,v in partition.items()},native_get_length_counters=entries['qjs_bc_resume_native_property_ic_get_length'],raw_profile_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in O.glob('*.profraw')},profdata_sha256=hashlib.sha256((O/'handlers.profdata').read_bytes()).hexdigest())
(O/'summary.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ['native_get_length_counters']},indent=2))
