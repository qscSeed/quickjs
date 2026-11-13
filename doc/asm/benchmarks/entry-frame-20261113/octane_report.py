#!/usr/bin/env python3
"""Verify and archive the complete frozen before/current Octane cohort."""
import gzip
import hashlib
import json
from pathlib import Path
import statistics

here=Path(__file__).resolve().parent
root=here.parents[3]
source=root/'.obj-entry-frame/octane-full'
out=here/'octane'

def read(path):return json.loads(path.read_text())
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(name,data):
    path=out/name
    if path.exists():assert path.read_bytes()==data,'refuse overwrite: '+str(path)
    else:path.write_bytes(data)
def record(name,data):save(name,(json.dumps(data,indent=2)+'\n').encode())

metadata=read(source/'metadata.json');runs=read(source/'runs.json');summary=read(source/'summary.json')
assert metadata['rounds']==3 and metadata['suite'] is None and 'finished' in metadata
assert len(runs)==12 and len(metadata['bytecode_sha256'])==21
assert all(r['valid'] and r['returncode']==0 and len(r['scores'])==18 for r in runs)
assert len({tuple(sorted(r['scores'])) for r in runs})==1
assert all(len([r for r in runs if r['variant']==label])==3 for label in metadata['binaries'])
for data in metadata['binaries'].values():assert digest(Path(data['path']))==data['sha256']
for name,sha in metadata['source_sha256'].items():assert digest(root/name)==sha,name
for metric,variants in summary.items():
    for label,data in variants.items():
        values=[r['scores'][metric] for r in runs if r['variant']==label]
        assert values==data['values'] and statistics.median(values)==data['median']
proofs={label:read(root/path/'proof.json') for label,path in
        [('before',Path('.obj-register-state/adopted')),('current',Path('.obj-entry-frame/saved-pool'))]}
for proof in proofs.values():
    assert proof['profile']=='off' and not proof['LTO']
    assert proof['handler_optimization']=='O3' and proof['C_optimization']=='O2'
for name,sha in proofs['current']['native_source_sha256'].items():assert digest(root/name)==sha,name

analysis={}
for mode in ('plain','tos'):
    old,new='before_'+mode,'current_'+mode
    metrics={metric:{'before':v[old]['median'],'current':v[new]['median'],
                     'change_percent':100*(v[new]['median']/v[old]['median']-1),
                     'before_cv_percent':v[old]['cv_percent'],'current_cv_percent':v[new]['cv_percent']}
             for metric,v in summary.items()}
    paired=[]
    for round_ in (1,2,3):
        values={r['variant']:r['scores']['Score (version 9)'] for r in runs if r['round']==round_}
        paired.append({'round':round_,'before':values[old],'current':values[new],
                       'change_percent':100*(values[new]/values[old]-1)})
    analysis[mode]={'metrics':metrics,'paired_totals':paired}

out.mkdir(exist_ok=True)
for name in ('metadata.json','runs.json','summary.json'):save(name,(source/name).read_bytes())
for name,proof in proofs.items():record(name+'-build-proof.json',proof)
record('analysis.json',analysis)
logs={p.name:p.read_text() for p in sorted((source/'logs').glob('*.log'))}
assert len(logs)==12
save('logs.json.gz',gzip.compress((json.dumps(logs,indent=2)+'\n').encode(),mtime=0))
if (root/'.obj-entry-frame/host-observations.json').exists():
    save('host-observations.json',(root/'.obj-entry-frame/host-observations.json').read_bytes())
for mode,data in analysis.items():
    print(mode,json.dumps(data['metrics']['Score (version 9)']))
