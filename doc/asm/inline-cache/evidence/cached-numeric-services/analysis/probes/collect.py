from pathlib import Path
import subprocess,os,json
R=Path.cwd();O=R/'.obj-cache-cause/probes';M=R.parent/'quickjs-llvm-ic-metadata/.obj-ic-metadata';mapping=json.loads((O/'mapping.json').read_text());prof=subprocess.check_output(['xcrun','--find','llvm-profdata'],text=True).strip()
subprocess.run(['clang','-O2','-I.','-fprofile-instr-generate',str(O/'calibrate.c'),str(O/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(O/'calibrate')],check=True)
def collect(name,cmd):
 raw=O/(name+'.profraw');data=O/(name+'.profdata');p=subprocess.run(cmd,capture_output=True,text=True,env={**os.environ,'LLVM_PROFILE_FILE':str(raw)},timeout=180);(O/(name+'.log')).write_text(p.stdout+p.stderr);assert p.returncode==0,p.stdout+p.stderr;subprocess.run([prof,'merge','-o',str(data),str(raw)],check=True);txt=subprocess.check_output([prof,'show','--all-functions','--counts','--text',str(data)],text=True);(O/(name+'.txt')).write_text(txt);counts={}
 for chunk in txt.split('\n\n'):
  ls=chunk.strip().splitlines()
  if not ls or ls[0] not in mapping:continue
  f=mapping[ls[0]];values=list(map(int,ls[6:]));assert len(values)==len(f['blocks']);counts[f['function']]={b['block']:v for b,v in zip(f['blocks'],values)}
 def total(fn,suffix):return sum(v for k,v in counts.get(fn,{}).items() if k.endswith('_'+suffix))
 groups={}
 for op in ['get_field','get_field2','get_length','put_field','get_array_el','get_array_el2','get_array_el3','put_array_el']:
  entry=[f'qjs_asm_handler_{op}',f'qjs_bc_cached_{op}'];probe='qjs_bc_resume_keyed_probe_'+op;groups[op]=dict(entries=sum(total(f,'entry') for f in entry),primitive=sum(total(f,'ic_primitive') for f in entry),named_miss=sum(total(f,'ic_record_miss') for f in entry),named_own=sum(total(f,'ic_direct_slot') for f in entry),keyed_hash=total('qjs_bc_resume_keyed_hash_'+op,'entry'),keyed_probe=total(probe,'entry'),keyed_slow=total(probe,'keyed_slow'),keyed_own=total(probe,'ic_direct_slot'),keyed_special=total(probe,'ic_other_handler'))
 return dict(name=name,groups=groups,counts=counts,c_phases=[json.loads(l[6:]) for l in p.stderr.splitlines() if l.startswith('CAUSE ')])
cal=[]
for name in ['keyed-own','keyed-primitive','named-own','named-primitive']:
 r=collect(name,[str(O/'calibrate'),name]);g=r['groups']['get_array_el' if name.startswith('keyed') else 'get_field'];assert g['entries']==1000,(name,g)
 if name.startswith('keyed'):assert g['keyed_hash']==g['keyed_probe']==1000 and g['keyed_own']==(1000 if name.endswith('own') else 0) and g['keyed_slow']==(0 if name.endswith('own') else 1000),(name,g)
 else:assert g['primitive']==(0 if name.endswith('own') else 1000) and g['named_own']==(1000 if name.endswith('own') else 0),(name,g)
 cal.append(r);print('CALIBRATION PASS',name,g,flush=True)
(O/'calibration.json').write_text(json.dumps(cal,indent=2)+'\n');rows=[]
for suite in ['Crypto','Typescript','Splay','CodeLoad']:
 r=collect(suite,[str(O/'fixed-octane'),'--run',str(M/'plain/bytecode'),'--suite',suite]);rows.append(r);(O/'results.json').write_text(json.dumps(rows,indent=2)+'\n');print('PROBES',suite,r['groups'],flush=True)
print('CALIBRATED KEYED PROBE INVENTORY COMPLETE',flush=True)
