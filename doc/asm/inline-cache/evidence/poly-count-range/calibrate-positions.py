from pathlib import Path
import os,json,subprocess
R=Path.cwd();O=R/'.obj-ic-poly-probe';P=R/'.obj-ic-slot-learning';prof=subprocess.check_output(['xcrun','--find','llvm-profdata'],text=True).strip();rows=[]
for mode in ('plain','tos'):
 D=O/'positions'/mode;exe=D/'calibrate';subprocess.run(['clang','-O2','-I.','-fprofile-instr-generate',str(P/'calibrate.c'),str(D/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(exe)],check=True);mapping=json.loads((D/'mapping.json').read_text())
 for name,wanted in [('poly',[500,0,0]),('poly4',[2499,2499,2499])]:
  raw=D/(name+'.profraw');data=D/(name+'.profdata');p=subprocess.run([str(exe),str(P/(name+'.js'))],capture_output=True,text=True,env={**os.environ,'LLVM_PROFILE_FILE':str(raw)});(D/(name+'.log')).write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
  subprocess.run([prof,'merge','-o',str(data),str(raw)],check=True);txt=subprocess.check_output([prof,'show','--all-functions','--counts','--text',str(data)],text=True);(D/(name+'.txt')).write_text(txt)
  counts={}
  for chunk in txt.split('\n\n'):
   ls=chunk.strip().splitlines()
   if not ls or ls[0] not in mapping:continue
   f=mapping[ls[0]];vs=list(map(int,ls[6:]));assert len(vs)==len(f['blocks']);counts[f['function']]={b['block']:v for b,v in zip(f['blocks'],vs)}
  fs=['qjs_asm_handler_get_field']+(['qjs_bc_cached_get_field'] if mode=='tos' else [])
  actual=[sum(counts[f].get('own_hit_'+str(i),0) for f in fs) for i in (1,2,3)];assert actual==wanted,(mode,name,actual,wanted)
  rows.append(dict(mode=mode,case=name,actual=actual,expected=wanted));print(mode,name,actual,'PASS',flush=True)
(O/'positions-calibration.json').write_text(json.dumps(rows,indent=2)+'\n')
