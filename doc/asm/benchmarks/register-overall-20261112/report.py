#!/usr/bin/env python3
"""Archive and verify completed full Octane runs; do not execute benchmarks."""
import gzip
import hashlib
import json
from pathlib import Path
import statistics

here=Path(__file__).resolve().parent;root=here.parents[3]
source=root/'.obj-register-overall/full'
def read(path):return json.loads(path.read_text())
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(name,data):
    path=here/name;path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():assert path.read_bytes()==data,'refuse to overwrite '+str(path)
    else:path.write_bytes(data)
def record(name,value):save(name,(json.dumps(value,indent=2)+'\n').encode())

metadata=read(source/'metadata.json');runs=read(source/'runs.json');summary=read(source/'summary.json')
assert len(runs)==18 and metadata['rounds']==3 and metadata['suite'] is None
assert 'finished' in metadata and len(metadata['bytecode_sha256'])==21
assert all(r['valid'] and r['returncode']==0 and len(r['scores'])==18 for r in runs)
assert len({tuple(sorted(r['scores'])) for r in runs})==1
assert all(len([r for r in runs if r['variant']==name])==3 for name in metadata['binaries'])
for name,data in metadata['binaries'].items():assert digest(Path(data['path']))==data['sha256'],name
for name,sha in metadata['source_sha256'].items():assert digest(root/name)==sha,name
for suite,variants in summary.items():
    for name,data in variants.items():
        values=[r['scores'][suite] for r in runs if r['variant']==name]
        assert values==data['values'] and statistics.median(values)==data['median']

proofs={}
for label,path in [('original','.obj-native-repair/live-callee'),('snapshot','.obj-state-loads/final'),('current','.obj-register-state/adopted')]:
    proof=read(root/path/'proof.json')
    assert proof['profile']=='off' and not proof['LTO']
    assert proof['C_source_commit']=='e05db22'
    assert proof['handler_optimization']=='O3' and proof['C_optimization']=='O2'
    proofs[label]=proof
    record(label+'-build-proof.json',proof)
for mode in ['plain','tos']:
    assert len({p['modes'][mode]['C_library_source_sha256'] for p in proofs.values()})==1

analysis={}
for mode in ['plain','tos']:
    metrics={}
    for suite,variants in summary.items():
        values={v:variants[v+'_'+mode]['median'] for v in ['original','snapshot','current']}
        metrics[suite]={'medians':values,
            'current_vs_original_percent':100*(values['current']/values['original']-1),
            'current_vs_snapshot_percent':100*(values['current']/values['snapshot']-1),
            'snapshot_vs_original_percent':100*(values['snapshot']/values['original']-1)}
    analysis[mode]={'metrics':metrics}
    analysis[mode]['paired_total_changes']=[{'round':round_,
        'current_vs_original_percent':100*(next(r for r in runs if r['variant']=='current_'+mode and r['round']==round_)['scores']['Score (version 9)']/next(r for r in runs if r['variant']=='original_'+mode and r['round']==round_)['scores']['Score (version 9)']-1),
        'current_vs_snapshot_percent':100*(next(r for r in runs if r['variant']=='current_'+mode and r['round']==round_)['scores']['Score (version 9)']/next(r for r in runs if r['variant']=='snapshot_'+mode and r['round']==round_)['scores']['Score (version 9)']-1)} for round_ in [1,2,3]]

for file in ['metadata.json','runs.json','summary.json']:save(file,(source/file).read_bytes())
logs={p.name:p.read_text() for p in sorted((source/'logs').glob('*.log'))}
assert len(logs)==18
save('logs.json.gz',gzip.compress((json.dumps(logs,indent=2)+'\n').encode(),mtime=0))
record('analysis.json',analysis)
save('host-observations.json',(root/'.obj-register-overall/host-observations.json').read_bytes())
for mode,data in analysis.items():
    print(mode,json.dumps(data['metrics']['Score (version 9)'],indent=2))
