from pathlib import Path
import hashlib,json,re,shutil,statistics,subprocess,time
ROOT=Path(__file__).resolve().parents[4]
OUT=ROOT/'.obj-crypto-diagnosis';OUT.mkdir(exist_ok=True)
original=ROOT.parent/'quickjs-ic-bench/octane'
bytecode=ROOT.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode'
run_source=(original/'run.js').read_text()
footer='\nprint("CRYPTO_PHASES "+JSON.stringify(BenchmarkSuite.suites[0].results.map(function(r){return [r.benchmark.name,r.time]})));\n'
for seed in ['native','fixed']:
    src=OUT/('source-'+seed);src.mkdir(exist_ok=True)
    for p in original.glob('*.js'):
        if p.name=='run.js':continue
        q=src/p.name
        if not q.exists():q.symlink_to(p)
    s=run_source
    if seed=='fixed':s=s.replace("load(base_dir + 'crypto.js');","BenchmarkSuite.ResetRNG();\nload(base_dir + 'crypto.js');")
    s=s.replace('var success = true;','print("CRYPTO_POOL "+JSON.stringify(rng_pool));\nvar success = true;')
    (src/'run.js').write_text(s+footer)
    built=OUT/('compiled-'+seed);built.mkdir(exist_ok=True)
    subprocess.run([str(ROOT/'.obj-direct/tos/candidate'),'--compile',str(src),str(built)],check=True,stdout=subprocess.DEVNULL)
    target=OUT/('bytecode-'+seed);target.mkdir(exist_ok=True)
    for p in bytecode.glob('*.qbc'):
        q=target/p.name
        if p.name=='run.js.qbc':shutil.copy2(built/p.name,q)
        elif not q.exists():q.symlink_to(p)

bins={}
for mode in ['plain','tos']:
    for variant,folder in [('old','.obj-direct'),('new','.obj-builtin-v2')]:
        p=OUT/'bin'/(mode+'-'+variant);p.parent.mkdir(exist_ok=True)
        shutil.copy2(ROOT/folder/mode/'candidate',p);bins[mode+'-'+variant]=p

samples=[]
for rnd in range(6):
    for seed in (['native','fixed'] if rnd%2==0 else ['fixed','native']):
        for v in (['old','new'] if rnd%2==0 else ['new','old']):
            binary=bins['tos-'+v]
            p=subprocess.run([str(binary),'--run',str(OUT/('bytecode-'+seed)),'--suite','Crypto'],capture_output=True,text=True,timeout=60)
            assert p.returncode==0,(p.stdout,p.stderr)
            assert 'bytecode_files_loaded=21 source_files_loaded=0' in p.stderr
            pool=json.loads(re.search(r'^CRYPTO_POOL (.+)$',p.stdout,re.M)[1])
            phases=dict(json.loads(re.search(r'^CRYPTO_PHASES (.+)$',p.stdout,re.M)[1]))
            score=int(re.search(r'^Crypto: (\d+)$',p.stdout,re.M)[1])
            samples.append({'round':rnd+1,'seed':seed,'variant':v,'score':score,'phase_usec':phases,
                'pool_sha256':hashlib.sha256(bytes(pool)).hexdigest()})
            (OUT/f'suite-{rnd+1}-{seed}-{v}.log').write_text(p.stdout+p.stderr)
            (OUT/'suite-progress.json').write_text(json.dumps(samples,indent=2)+'\n')
    print('SUITE ROUND',rnd+1,flush=True)
summary={}
for seed in ['native','fixed']:
    a={v:[r for r in samples if (r['seed'],r['variant'])==(seed,v)] for v in ['old','new']}
    if seed=='fixed':assert len({r['pool_sha256'] for rows in a.values() for r in rows})==1
    summary[seed]={'score_change_percent':100*(statistics.geometric_mean(n['score']/o['score'] for o,n in zip(a['old'],a['new']))-1),
        'phase_elapsed_change_percent':{k:100*(statistics.geometric_mean(n['phase_usec'][k]/o['phase_usec'][k] for o,n in zip(a['old'],a['new']))-1) for k in ['Encrypt','Decrypt']},
        'scores':{v:[r['score'] for r in a[v]] for v in a}}
print(json.dumps(summary,indent=2),flush=True)
(OUT/'suite-results.json').write_text(json.dumps({'samples':samples,'summary':summary,
    'binary_sha256':{k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in bins.items()},
    'original_crypto_bytecode_sha256':hashlib.sha256((bytecode/'crypto.js.qbc').read_bytes()).hexdigest()},indent=2)+'\n')
