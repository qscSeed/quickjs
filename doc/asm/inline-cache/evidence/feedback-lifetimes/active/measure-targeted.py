from pathlib import Path
import datetime,hashlib,json,re,statistics,subprocess
from environment import checked_run,snapshot
R=Path.cwd();O=R/'.obj-active-guard';D=O/'targeted';(D/'logs').mkdir(parents=True,exist_ok=True)
S=R.parent/'quickjs-llvm-ic-sparse/.obj-sparse'
names=['parent','current'];bins={'parent':S/'tos/octane','current':O/'tos/octane'}
inputs=R.parent/'quickjs-llvm-ic-metadata/.obj-ic-metadata/plain/bytecode'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
files=[p for p in R.glob('quickjs*') if p.is_file() and p.suffix in ('.c','.h','.inc')]+list((R/'tools/asmgen').glob('*.py'))+[R/'tools/asmgen/contract.json']
sources={str(p.relative_to(R)):sha(p) for p in files}
start=datetime.datetime.now().astimezone()
meta=dict(started=start.isoformat(),reference_commit='3012801 (same runtime as 5ac716c)',
          scope='3 rotating rounds, isolated standard Octane, cached ABI; invalid-empty active guard contract12; original21/v7 checks; no PGO/LTO',
          source=sources,binaries={n:dict(path=str(p),sha256=sha(p)) for n,p in bins.items()},state_start=snapshot())
(D/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n');rows=[];watch=[]
for rnd,order in enumerate([names,names[::-1],names],1):
    for suite in ('Typescript','Splay','CodeLoad','Gameboy'):
        for name in order:
            assert sha(bins[name])==meta['binaries'][name]['sha256']
            command=['/usr/bin/time','-l',str(bins[name]),'--run',str(inputs),'--suite',suite]
            print('BEGIN',rnd,name,suite,flush=True)
            p=checked_run(command,D/'logs'/f'{rnd}-{name}-{suite}.log',watch)
            scores={m[1]:float(m[2]) for m in re.finditer(r'^(.+): ([0-9]+(?:\.[0-9]+)?)\s*$',p['stdout'],re.M)}
            assert p['returncode']==0 and suite in scores and 'bytecode_files_loaded=21 source_files_loaded=0' in p['stderr'],p
            rows.append(dict(round=rnd,suite=suite,variant=name,command=command,scores=scores,**{key:p[key] for key in ('seconds','before','after','noise')}))
            (D/'runs.json').write_text(json.dumps(rows,indent=2)+'\n')
            print('END',rnd,name,suite,scores[suite],flush=True)
            if p['noise']:
                (D/'invalid-cohort.json').write_text(json.dumps(dict(reason='unrelated CPU activity',sample=rows[-1],retained_samples=len(rows)),indent=2)+'\n')
                raise RuntimeError('Entire targeted cohort not accepted; all raw samples retained')
end=datetime.datetime.now().astimezone();events=[]
for line in subprocess.check_output(['pmset','-g','log'],text=True).splitlines():
    if re.search(r'\b(?:Sleep|DarkWake|Wake)\s{2,}',line):
        try:date=datetime.datetime.strptime(line[:25],'%Y-%m-%d %H:%M:%S %z')
        except ValueError:continue
        if start.replace(microsecond=0)<=date<=end:events.append(line)
assert not events,events
assert sources=={str(p.relative_to(R)):sha(p) for p in files}
meta.update(finished=end.isoformat(),sleep_wake_events=events)
summary={}
for suite in ('Typescript','Splay','CodeLoad','Gameboy'):
    a=[r['scores'][suite] for r in rows if r['suite']==suite and r['variant']=='parent']
    b=[r['scores'][suite] for r in rows if r['suite']==suite and r['variant']=='current']
    ratios=[y/x for x,y in zip(a,b)]
    summary[suite]=dict(parent=a,current=b,change_percent=100*(statistics.geometric_mean(ratios)-1),paired_changes_percent=[100*(x-1) for x in ratios])
(D/'results.json').write_text(json.dumps(dict(metadata=meta,summary=summary,samples=rows),indent=2)+'\n')
print('TARGETED COMPLETE',json.dumps(summary),flush=True)
