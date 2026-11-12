#!/usr/bin/env python3
"""Archive and verify completed state-load experiments; never run benchmarks."""
import gzip
import hashlib
import json
from pathlib import Path
import statistics
import subprocess
import sys

here=Path(__file__).resolve().parent
root=here.parents[3]
objects=root/'.obj-state-loads'
sys.path.insert(0,str(root/'tools/asmgen'))
from compiler import tool
from objectfile import ObjectFile


def read(path):return json.loads(path.read_text())
def save(name,data):
    path=here/name;path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():assert path.read_bytes()==data,'refuse to replace evidence: '+str(path)
    else:path.write_bytes(data)
def record(name,value):save(name,(json.dumps(value,indent=2)+'\n').encode())


result={'fixed_cpu_time_changes_percent':{},'focused_score_changes_percent':{}}
for name,source in [('fixed',objects/'fixed'),('rest-repeat',objects/'rest-repeat'),
                    ('DeltaBlue',objects/'focused/DeltaBlue'),('Typescript',objects/'focused/Typescript')]:
    for filename in ['metadata.json','runs.json','summary.json']:save(name+'/'+filename,(source/filename).read_bytes())
    logs={str(p.relative_to(source)):p.read_text() for p in sorted((source/'logs').glob('*.log'))}
    save(name+'/logs.json.gz',gzip.compress((json.dumps(logs,indent=2)+'\n').encode(),mtime=0))
    runs=read(source/'runs.json');summary=read(source/'summary.json')
    if name in ('fixed','rest-repeat'):
        changes={}
        for case,variants in summary.items():
            assert len({r['checksum'] for r in runs if r['name']==case})==1
            values={}
            for variant,data in variants.items():
                samples=[r['process_cpu_ms'] for r in runs if r['name']==case and r['variant']==variant]
                assert len(samples)==5 and statistics.median(samples)==data['process_cpu_ms']['median']
                values[variant]=statistics.median(samples)
            changes[case]={mode:(values['after_'+mode]/values['before_'+mode]-1)*100 for mode in ['plain','tos']}
        result['fixed_cpu_time_changes_percent'][name]=changes
    else:
        assert len(runs)==12 and all(r['valid'] and r['returncode']==0 for r in runs)
        assert len(read(source/'metadata.json')['bytecode_sha256'])==21
        for variant,data in summary[name].items():
            assert statistics.median(r['scores'][name] for r in runs if r['variant']==variant)==data['median']
        result['focused_score_changes_percent'][name]={mode:(summary[name]['after_'+mode]['median']/summary[name]['before_'+mode]['median']-1)*100 for mode in ['plain','tos']}

save('build-proof.json',(objects/'final/proof.json').read_bytes())
save('extra-tests.json',(objects/'final/extra-tests.json').read_bytes())
save('compiler.log',(objects/'compiler-checked.log').read_bytes())
save('code-proof.json',(objects/'code-proof.json').read_bytes())
for tag in ['fixed-output-probe','pinned-output-probe']:
    save(tag+'.json',(objects/tag/'result.json').read_bytes())
proof=read(objects/'final/proof.json')
assert proof['profile']=='off' and not proof['LTO']
assert proof['handler_optimization']=='O3' and proof['C_optimization']=='O2'
assert all(t['returncode']==0 for mode in proof['modes'].values() for t in mode['tests'])
extra=read(objects/'final/extra-tests.json')
assert len(extra)==24 and all(t['returncode']==0 for t in extra)
assert 'Ran 130 tests' in (objects/'compiler-checked.log').read_text()
for table in ['C_source_sha256','native_source_sha256']:
    for name,sha in proof[table].items():assert hashlib.sha256((root/name).read_bytes()).hexdigest()==sha,name
evidence={}
for mode in ['plain','tos']:
    after_manifest=read(objects/'final'/mode/'generated/manifest.json')
    snapshots=[f['name'] for f in after_manifest['functions'] if f.get('register_snapshots')]
    result[mode+'_snapshot_regions']=len(snapshots)
    assert len(snapshots)==(26 if mode=='plain' else 52)
    assert after_manifest['profile']=='off' and not after_manifest['static_branch_hints']
    assert after_manifest['object_audit']['normal_calls']==after_manifest['object_audit']['returns']==0
    for label,base in [('before',root/'.obj-native-repair/live-callee'),('after',objects/'final')]:
        generated=base/mode/'generated';m=read(generated/'manifest.json');o=ObjectFile((generated/'handlers.o').read_bytes())
        starts=sorted(o.symbols['_'+f['name']][0] for f in m['functions'])
        text=subprocess.check_output([tool('llvm-objdump','clang'),'-d','--no-show-raw-insn',str(generated/'handlers.o')],text=True)
        lines=text.splitlines();snippets={}
        for name in ['get_var_ref0','rest','check_ctor','invalid','ret']:
            symbol='_qjs_asm_handler_'+name;start,section=o.symbols[symbol]
            end=min([pc for pc in starts if pc>start]+[o.sections[section].address+o.sections[section].size])
            import re
            snippets[name]='\n'.join(line for line in lines if (match:=re.match(r'^\s*([0-9a-f]+):',line)) and start<=int(match[1],16)<end)
        evidence[label+'_'+mode]=snippets
record('machine-evidence.json',evidence);record('analysis.json',result)
save('source.patch',subprocess.check_output(['git','diff','0a8ded4','--','tools/asmgen'],cwd=root))
print(json.dumps(result,indent=2))
