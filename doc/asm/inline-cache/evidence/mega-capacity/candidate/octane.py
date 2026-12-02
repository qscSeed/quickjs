"""Three complete rotating rounds; never remove a scored sample."""
from pathlib import Path
import argparse,datetime,hashlib,json,re,statistics,subprocess
from environment import checked_run,snapshot
p=argparse.ArgumentParser();p.add_argument('--include-original',action='store_true');args=p.parse_args()
R=Path.cwd();O=R/'.obj-capacity';D=O/'full-octane';(D/'logs').mkdir(parents=True,exist_ok=True)
assert not (D/'runs.json').exists(),'Preserve any existing cohort; use a distinct output directory'
P=R.parent/'quickjs-llvm-ic';S=R.parent/'quickjs-llvm-ic-sparse/.obj-sparse'
NEW=R.parent/'quickjs-llvm-ic-metadata/.obj-ic-metadata/plain/bytecode';OLD=R.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode'
variants=['original','parent','current'] if args.include_original else ['parent','current']
names=[mode+'-'+variant for mode in ['plain','tos'] for variant in variants]
bins={name:(P/'.obj-ic-vector'/name.split('-')[0]/'octane-baseline' if name.endswith('-original') else (S if name.endswith('-parent') else O)/name.split('-')[0]/'octane') for name in names}
inputs={name:OLD if name.endswith('-original') else NEW for name in names}
expected={'Richards','DeltaBlue','Crypto','RayTrace','EarleyBoyer','RegExp','Splay','SplayLatency','NavierStokes','PdfJS','Mandreel','MandreelLatency','Gameboy','CodeLoad','Box2D','zlib','Typescript','Score (version 9)'}
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
files=[p for p in R.glob('quickjs*') if p.is_file() and p.suffix in ('.c','.h','.inc')]+list((R/'tools/asmgen').glob('*.py'))+[R/'tools/asmgen/contract.json']
sources={str(p.relative_to(R)):sha(p) for p in files}
start=datetime.datetime.now().astimezone();meta=dict(started=start.isoformat(),rounds=3,pgo=False,lto=False,scope='Unmodified original21 Octane; same source/checks; original uses matching frozen bytecodes, parent/current v7; capacity only, contract13',reference=dict(original='68a1166',parent='41e2552 runtime 3012801 / 5ac716c'),source=sources,binaries={n:dict(path=str(b),sha256=sha(b)) for n,b in bins.items()},state_start=snapshot(),environment_requirement='Canonical PERF_STATUS.json exclusive lock; quiet preflight; AC/caffeinate; no sleep/wake; no overlapping build/test/profile; full process observations')
(D/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n');rows=[];watch=[]
for name in names:
    print('WARMUP',name,flush=True)
    run=checked_run([str(bins[name]),'--run',str(inputs[name]),'--suite','Richards'],D/'logs'/('warmup-'+name+'.log'),watch)
    assert run['returncode']==0
    if run['noise']:
        (D/'invalid-cohort.json').write_text(json.dumps(dict(stage='warmup',variant=name,noise=run['noise']),indent=2)+'\n');raise RuntimeError('Interference observed during warmup; no scored cohort accepted')
orders=[names,names[::-1],names[len(names)//2:]+names[:len(names)//2]]
for round_,order in enumerate(orders,1):
    for name in order:
        assert sha(bins[name])==meta['binaries'][name]['sha256']
        print('BEGIN OCTANE',round_,name,flush=True)
        command=['/usr/bin/time','-l',str(bins[name]),'--run',str(inputs[name])]
        run=checked_run(command,D/'logs'/f'{round_}-{name}.log',watch)
        scores={m[1]:float(m[2]) for m in re.finditer(r'^(.+): ([0-9]+(?:\.[0-9]+)?)\s*$',run['stdout'],re.M)}
        valid=run['returncode']==0 and set(scores)==expected and 'bytecode_files_loaded=21 source_files_loaded=0' in run['stderr']
        usage={m[2]:int(m[1]) for m in re.finditer(r'^\s*(\d+)\s+(maximum resident set size|involuntary context switches|voluntary context switches|instructions retired|cycles elapsed|page reclaims|page faults)\s*$',run['stderr'],re.M)}
        row=dict(round=round_,variant=name,command=command,valid=valid,scores=scores,usage=usage,**{k:run[k] for k in ['returncode','seconds','before','after','noise']});rows.append(row)
        (D/'runs.json').write_text(json.dumps(rows,indent=2)+'\n')
        print('END OCTANE',round_,name,'score',scores.get('Score (version 9)'),'seconds',round(run['seconds'],2),'valid',valid,flush=True)
        assert valid,run['stdout']+run['stderr']
        if run['noise']:
            (D/'invalid-cohort.json').write_text(json.dumps(dict(stage='scored',retained_samples=len(rows),sample=row),indent=2)+'\n');raise RuntimeError('Whole cohort invalidated by external activity; all raw samples retained')
end=datetime.datetime.now().astimezone();events=[]
for line in subprocess.check_output(['pmset','-g','log'],text=True).splitlines():
    if re.search(r'\b(?:Sleep|DarkWake|Wake)\s{2,}',line):
        try:date=datetime.datetime.strptime(line[:25],'%Y-%m-%d %H:%M:%S %z')
        except ValueError:continue
        if start.replace(microsecond=0)<=date<=end:events.append(line)
assert not events,events
assert sources=={str(p.relative_to(R)):sha(p) for p in files}
for name in names:assert sha(bins[name])==meta['binaries'][name]['sha256']
total='Score (version 9)';components=sorted(expected-{total});throughput=[name for name in components if not name.endswith('Latency')]
summary={};contrasts={}
for name in names:
    samples=[row for row in rows if row['variant']==name];scores=[row['scores'][total] for row in samples]
    summary[name]=dict(scores=scores,geometric_mean=statistics.geometric_mean(scores),median=statistics.median(scores),cv_percent=100*statistics.stdev(scores)/statistics.mean(scores),median_elapsed_seconds=statistics.median(row['seconds'] for row in samples),median_max_rss_bytes=statistics.median(row['usage']['maximum resident set size'] for row in samples))
for mode in ['plain','tos']:
    contrasts[mode]={}
    for reference in [variant for variant in variants if variant!='current']:
        before=[row for row in rows if row['variant']==mode+'-'+reference];after=[row for row in rows if row['variant']==mode+'-current'];comparison={}
        for label,keys in [('total',[total]),('throughput',throughput),*[(name,[name]) for name in components]]:
            ratios=[statistics.geometric_mean(b['scores'][key]/a['scores'][key] for key in keys) for a,b in zip(before,after)]
            comparison[label]=dict(change_percent=100*(statistics.geometric_mean(ratios)-1),paired_changes_percent=[100*(ratio-1) for ratio in ratios])
        contrasts[mode][reference+'-to-current']=comparison
meta.update(finished=end.isoformat(),sleep_wake_events=events,state_end=snapshot())
(D/'results.json').write_text(json.dumps(dict(metadata=meta,summary=summary,contrasts=contrasts,samples=rows),indent=2)+'\n')
print('FULL OCTANE COMPLETE',json.dumps(summary),flush=True)
