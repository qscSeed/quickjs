"""Verify whole-program profile scope and the final counter-free executables."""
import hashlib
import json
from pathlib import Path
import re
import sys
sys.path.insert(0,str(Path.cwd()/'tools/asmgen'))
from objectfile import ObjectFile

out=Path.cwd()/'.obj-octane-whole-pgo-20261116/retry'
assert json.loads((out/'prepare-complete.json').read_text())['complete']
assert all(r['returncode']==0 for r in json.loads((out/'commands.json').read_text()))
digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()

def text_info(path):
    obj=ObjectFile(path.read_bytes());s=obj.section('__text','.text')
    return {'bytes':s.size,'sha256':hashlib.sha256(obj.data[s.offset:s.offset+s.size]).hexdigest()}

result={}
for mode in ('plain','tos'):
    work=out/mode
    train=json.loads((work/'train-objects.json').read_text())
    use=json.loads((work/'use-objects.json').read_text())
    manifest={p:json.loads((work/p/'generated/manifest.json').read_text()) for p in ('off','train','use')}
    for phase,expected in (('off','off'),('train','generate'),('use','use')):
        assert manifest[phase]['profile']==expected
        assert not manifest[phase]['inline_compact_calls'] and not manifest[phase]['captured_branch_fusion']
        assert not manifest[phase]['static_branch_hints']
        assert manifest[phase]['generated_runtime_handlers']==250 and manifest[phase]['remaining_runtime_handlers']==0
    assert manifest['use']['profile_sha256']==digest(work/'merged.profdata')
    assert any(Path(n).name=='quickjs.o' and v['counter_sections'] for n,v in train.items())
    assert any(Path(n).name=='handlers.o' and v['counter_sections'] for n,v in train.items())
    assert not any(v['counter_sections'] for v in use.values())
    entries={}
    for name in ('qjs.o','qjsc.o'):
        entries[name]={}
        for phase in ('off','train','use'):
            obj=ObjectFile((work/phase/name).read_bytes())
            counters=[n for n in obj.sections if 'prf_cnts' in n]
            assert bool(counters)==(phase=='train')
            entries[name][phase]={'sha256':digest(work/phase/name),'counter_sections':counters}
    text={}
    for name in ('quickjs.o','generated/handlers.o','quickjs-asm-aarch64.o'):
        text[name]={p:text_info(work/p/name) for p in ('off','use')}
    assert text['quickjs-asm-aarch64.o']['off']==text['quickjs-asm-aarch64.o']['use']
    assert text['quickjs.o']['off']['sha256']!=text['quickjs.o']['use']['sha256']
    assert text['generated/handlers.o']['off']['sha256']!=text['generated/handlers.o']['use']['sha256']
    counts=(out/'logs'/(mode+'-profile-counts.log')).read_text()
    records={}
    for m in re.finditer(r'^  ([^\n]+):\n(.*?)(?=^  [^\n]+:\n|\Z)',counts,re.M|re.S):
        block=re.search(r'Block counts: \[([^]]*)\]',m[2])
        if block:records.setdefault(m[1],[]).append(sum(map(int,re.findall(r'\d+',block[1]))))
    generated={f['name'] for f in manifest['train']['functions']}
    generated_counts={name:sum(records.get(name,[])) for name in generated}
    assert any(generated_counts.values())
    result[mode]={'training_library_objects_with_counters':sum(bool(v['counter_sections']) for v in train.values()),
                  'training_C_objects_with_counters':sum(bool(v['counter_sections']) for n,v in train.items() if Path(n).name!='handlers.o'),
                  'use_library_counter_objects':0,'entry_objects':entries,'native_text':text,
                  'generated_profile_records':sum(name in records for name in generated),
                  'generated_functions_executed':sum(value>0 for value in generated_counts.values()),
                  'generated_functions_total':len(generated),'counter_sums_are_not_call_counts_or_CPU_time':True,
                  'profile_sha256':digest(work/'merged.profdata')}
(out/'profile-use-proof.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
