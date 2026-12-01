from pathlib import Path
import hashlib,json,math,re,shutil,statistics,subprocess
ROOT=Path(__file__).resolve().parents[4];OUT=ROOT/'.obj-crypto-diagnosis'
BC=ROOT.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode'
src=OUT/'source-work';src.mkdir(exist_ok=True)
for p in (OUT/'source-fixed').glob('*.js'):
 if p.name!='run.js':(src/p.name).symlink_to(p.resolve()) if not (src/p.name).exists() else None
s=(OUT/'source-fixed/run.js').read_text().replace('BenchmarkSuite.config.doDeterministic = undefined;','BenchmarkSuite.config.doDeterministic = true;\n(function(s){s.benchmarks[0].deterministicIterations=512;s.benchmarks[1].deterministicIterations=32;})(BenchmarkSuite.suites.filter(function(s){return s.name===\'Crypto\';})[0]);')
(src/'run.js').write_text(s+'\nprint("CRYPTO_CIPHER "+encrypted);\n')
built=OUT/'compiled-work';built.mkdir(exist_ok=True)
subprocess.run([str(ROOT/'.obj-direct/tos/candidate'),'--compile',str(src),str(built)],check=True,stdout=subprocess.DEVNULL)
target=OUT/'bytecode-work';target.mkdir(exist_ok=True)
for p in BC.glob('*.qbc'):
 q=target/p.name
 if p.name=='run.js.qbc':shutil.copy2(built/p.name,q)
 elif not q.exists():q.symlink_to(p)
rows=[]
for rnd in range(6):
 for v in (['old','new'] if rnd%2==0 else ['new','old']):
  p=subprocess.run([str(OUT/'bin'/('tos-'+v)),'--run',str(target),'--suite','Crypto'],capture_output=True,text=True,timeout=60)
  assert p.returncode==0,(p.stdout,p.stderr)
  (OUT/f'work-{rnd+1}-{v}.log').write_text(p.stdout+p.stderr)
  phases=dict(json.loads(re.search(r'^CRYPTO_PHASES (.+)$',p.stdout,re.M)[1]))
  cipher=re.search(r'^CRYPTO_CIPHER (.+)$',p.stdout,re.M)[1]
  pool=json.loads(re.search(r'^CRYPTO_POOL (.+)$',p.stdout,re.M)[1])
  rows.append(dict(round=rnd+1,variant=v,phases_usec=phases,cipher_sha256=hashlib.sha256(cipher.encode()).hexdigest(),pool_sha256=hashlib.sha256(bytes(pool)).hexdigest()))
  (OUT/'work-progress.json').write_text(json.dumps(rows,indent=2)+'\n')
 print('WORK ROUND',rnd+1,flush=True)
assert len({r['cipher_sha256'] for r in rows})==len({r['pool_sha256'] for r in rows})==1
summary={}
a={v:[r for r in rows if r['variant']==v] for v in ['old','new']}
for k in ['Encrypt','Decrypt']:
 logs=[math.log(n['phases_usec'][k]/o['phases_usec'][k]) for o,n in zip(a['old'],a['new'])];m=statistics.mean(logs);h=2.570582*statistics.stdev(logs)/math.sqrt(len(logs))
 summary[k]=dict(elapsed_change_percent=100*math.expm1(m),paired_log_t95_percent=[100*math.expm1(m-h),100*math.expm1(m+h)],usec={v:[r['phases_usec'][k] for r in x] for v,x in a.items()})
(OUT/'work-results.json').write_text(json.dumps(dict(samples=rows,summary=summary,iterations=dict(Encrypt=512,Decrypt=32),same_warmup_iterations=True),indent=2)+'\n')
print(json.dumps(summary,indent=2),flush=True)
