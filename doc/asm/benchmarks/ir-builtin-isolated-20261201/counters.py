from pathlib import Path
import hashlib,importlib.util,json,os,shutil,signal,statistics,subprocess,sys
ROOT=Path(__file__).resolve().parents[4];OUT=ROOT/'.obj-crypto-diagnosis'
spec=importlib.util.spec_from_file_location('probe',ROOT/'doc/asm/benchmarks/js-call-whitebox-20261201/counter-probe.py')
probe=importlib.util.module_from_spec(spec);spec.loader.exec_module(probe)
bins={}
for mode in ['plain','tos']:
 for v,folder in [('old','.obj-direct'),('new','.obj-builtin-v2')]:
  p=OUT/'bin'/('qjs-'+mode+'-'+v);p.parent.mkdir(exist_ok=True)
  shutil.copy2(ROOT/folder/mode/'qjs',p);bins[mode+'-'+v]=p

def measure(key,phase,n):
 p=subprocess.Popen([str(bins[key]),'--std','--stack-size','8388608',str(OUT/'fixed.js'),phase,str(n)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
 try:
  probe.wait_for_stop(p);start=probe.snapshot(p.pid);os.kill(p.pid,signal.SIGCONT)
  probe.wait_for_stop(p);end=probe.snapshot(p.pid);os.kill(p.pid,signal.SIGCONT)
  stdout,stderr=p.communicate(timeout=10)
  assert p.returncode==0,(stdout,stderr)
  r=json.loads(stdout);r['instructions']=end.ri_instructions-start.ri_instructions;r['cycles']=end.ri_cycles-start.ri_cycles
  r['cpu_time_ticks']=(end.ri_user_time+end.ri_system_time)-(start.ri_user_time+start.ri_system_time)
  r['cipher_sha256']=hashlib.sha256(r.pop('cipher').encode()).hexdigest()
  assert r['cycles']>0 and r['instructions']>0
  return r
 finally:
  if p.poll() is None:p.kill();p.wait()

if len(sys.argv)>1 and sys.argv[1]=='smoke':
 for phase,n in [('Encrypt',64),('Decrypt',8)]:print(json.dumps(measure('tos-old',phase,n)),flush=True)
 raise SystemExit()
rows=[];checks={}
for rnd in range(12):
 for mode in (['plain','tos'] if rnd%2==0 else ['tos','plain']):
  for phase,n in [('Encrypt',128),('Decrypt',16)]:
   for v in (['old','new'] if rnd%2==0 else ['new','old']):
    r=measure(mode+'-'+v,phase,n)
    assert checks.setdefault((phase,n),r['cipher_sha256'])==r['cipher_sha256']
    rows.append({'round':rnd+1,'mode':mode,'variant':v,**r})
 (OUT/'counter-progress.json').write_text(json.dumps(rows,indent=2)+'\n')
 print('COUNTER ROUND',rnd+1,flush=True)
summary={}
for mode in ['plain','tos']:
 summary[mode]={}
 for phase in ['Encrypt','Decrypt']:
  a={v:[r for r in rows if (r['mode'],r['phase'],r['variant'])==(mode,phase,v)] for v in ['old','new']}
  summary[mode][phase]={k:100*(statistics.geometric_mean(n[k]/o[k] for o,n in zip(a['old'],a['new']))-1) for k in ['ms','instructions','cycles','cpu_time_ticks']}
print(json.dumps(summary,indent=2),flush=True)
(OUT/'counter-results.json').write_text(json.dumps({'samples':rows,'summary':summary,'hashes':{k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in bins.items()}},indent=2)+'\n')
