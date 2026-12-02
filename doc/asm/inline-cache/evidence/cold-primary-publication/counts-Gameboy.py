from pathlib import Path
import shutil,subprocess,json,os,hashlib
R=Path.cwd();O=R/'.obj-ic-primary-publication';D=O/'counts-Gameboy';D.mkdir(exist_ok=True);prof=subprocess.check_output(['xcrun','--find','llvm-profdata'],text=True).strip()
s=(R/'.obj-ic-suite-inventory/fixed-driver.c').read_text().replace('#include "../quickjs.h"','#include "quickjs.h"').replace('#include "../quickjs-libc.h"','#include "quickjs-libc.h"')
s=s.replace('static const char *const files[]','extern void __llvm_profile_reset_counters(void);\nstatic const char *const files[]').replace('    JSValue config=','    __llvm_profile_reset_counters();\n    JSValue config=',1);(D/'driver.c').write_text(s)
subprocess.run(['clang','-O2','-I.','-c',str(D/'driver.c'),'-o',str(D/'driver.o')],check=True);rows=[]
for mode in ('plain','tos'):
 P=R/'.obj-ic-poly-probe/positions'/mode;mapping=json.loads((P/'mapping.json').read_text())
 for version in ('parent','candidate'):
  B=(R/'.obj-ic-decoder' if version=='parent' else O)/mode;dest=D/(mode+'-'+version);dest.mkdir(exist_ok=True)
  shutil.copy2(B/'libquickjs.a',dest/'libquickjs.a');subprocess.run(['ar','r',str(dest/'libquickjs.a'),str(P/'handlers.o')],check=True)
  subprocess.run(['clang','-fprofile-instr-generate',str(D/'driver.o'),str(dest/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(dest/'fixed-octane')],check=True)
  raw=dest/'Gameboy.profraw';data=dest/'Gameboy.profdata';p=subprocess.run([str(dest/'fixed-octane'),'--run',str(R/'.obj-ic-vector/plain/bytecode'),'--suite','Gameboy'],capture_output=True,text=True,env={**os.environ,'LLVM_PROFILE_FILE':str(raw)},timeout=120);(dest/'Gameboy.log').write_text(p.stdout+p.stderr);assert p.returncode==0 and 'bytecode_files_loaded=21 source_files_loaded=0' in p.stderr,p.stdout+p.stderr
  subprocess.run([prof,'merge','-o',str(data),str(raw)],check=True);txt=subprocess.check_output([prof,'show','--all-functions','--counts','--text',str(data)],text=True);(dest/'Gameboy.txt').write_text(txt);counts={}
  for chunk in txt.split('\n\n'):
   ls=chunk.strip().splitlines()
   if not ls or ls[0] not in mapping:continue
   f=mapping[ls[0]];vs=list(map(int,ls[6:]));assert len(vs)==len(f['blocks']);counts[f['function']]={b['block']:v for b,v in zip(f['blocks'],vs)}
  groups={}
  for op in ('get_field','get_field2','get_length','put_field'):
   funcs=['qjs_asm_handler_'+op]+(['qjs_bc_cached_'+op] if mode=='tos' else []);bs=[counts[f] for f in funcs];total=lambda tail:sum(v for b in bs for k,v in b.items() if k.endswith('_'+tail));direct=[[v for k,v in b.items() if k.endswith('_ic_direct_slot')] for b in bs];assert all(len(x)==4 for x in direct)
   groups[op]=dict(entries=total('entry'),primary=sum(x[0] for x in direct),poly=sum(x[3] for x in direct),poly_by_index=[sum(b.get('own_hit_'+str(i),0) for b in bs) for i in (1,2,3)],miss=total('ic_record_miss'),poly_probes=total('ic_polymorphic'))
   assert sum(groups[op]['poly_by_index'])==groups[op]['poly']
  rows.append(dict(mode=mode,version=version,groups=groups,counts=counts));(O/'counts-Gameboy.json').write_text(json.dumps(rows,indent=2)+'\n');print(mode,version,groups,flush=True)
print('COUNTS PASS',flush=True)
