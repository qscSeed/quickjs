from pathlib import Path
import hashlib,json,shutil,statistics,subprocess,time

ROOT=Path(__file__).resolve().parents[4]
out=ROOT/'.obj-builtin-v2'
script=out/'micro.js'
frozen=out/'micro-bin';frozen.mkdir(exist_ok=True)
hashes={}
for mode in ['plain','tos']:
    for variant,folder in [('old','.obj-direct'),('new','.obj-builtin-v2')]:
        p=frozen/(mode+'-'+variant)
        shutil.copy2(ROOT/folder/mode/'qjs',p)
        hashes[str(p)]=hashlib.sha256(p.read_bytes()).hexdigest()
samples=[];checks={};start=time.strftime('%Y-%m-%dT%H:%M:%S%z')
for rnd in range(8):
    for mode in (['plain','tos'] if rnd%2==0 else ['tos','plain']):
        for variant in (['old','new'] if rnd%2==0 else ['new','old']):
            binary=frozen/(mode+'-'+variant)
            assert hashlib.sha256(binary.read_bytes()).hexdigest()==hashes[str(binary)]
            lines=subprocess.check_output([str(binary),str(script)],text=True).splitlines()
            assert len(lines)==16,lines
            for line in lines:
                case,ms,crc=line.split()
                assert float(ms)>0 and checks.setdefault(case,crc)==crc,(case,crc)
                samples.append({'round':rnd+1,'mode':mode,'variant':variant,'case':case,'ms':float(ms),'checksum':crc})
    (out/'micro-progress.json').write_text(json.dumps(samples,indent=2)+'\n')
    print('ROUND',rnd+1,flush=True)
summary={}
for mode in ['plain','tos']:
    summary[mode]={}
    for case in checks:
        a={v:[r['ms'] for r in samples if (r['mode'],r['case'],r['variant'])==(mode,case,v)] for v in ['old','new']}
        delta=100*(statistics.geometric_mean(y/x for x,y in zip(a['old'],a['new']))-1)
        summary[mode][case]={'old_median_ms':statistics.median(a['old']),'new_median_ms':statistics.median(a['new']),
            'paired_elapsed_change_percent':delta,'old_cv_percent':100*statistics.stdev(a['old'])/statistics.mean(a['old']),
            'new_cv_percent':100*statistics.stdev(a['new'])/statistics.mean(a['new'])}
        print(mode,case,f'{delta:+.2f}%',flush=True)
(out/'micro.json').write_text(json.dumps({'samples':samples,'summary':summary,'hashes':hashes,
    'script_sha256':hashlib.sha256(script.read_bytes()).hexdigest(),'started':start,
    'finished':time.strftime('%Y-%m-%dT%H:%M:%S%z'),'rounds':8,'pgo':False,'lto':False},indent=2)+'\n')
