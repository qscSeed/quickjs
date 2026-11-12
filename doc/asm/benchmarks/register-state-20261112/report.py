#!/usr/bin/env python3
"""Verify and archive completed runs; this script never executes benchmarks."""
import gzip
import hashlib
import json
from pathlib import Path
import re
import statistics
import subprocess
import sys

here=Path(__file__).resolve().parent;root=here.parents[3];objects=root/'.obj-register-state'
sys.path.insert(0,str(root/'tools/asmgen'))
from compiler import tool
from objectfile import ObjectFile

def read(path):return json.loads(path.read_text())
def save(name,data):
    path=here/name;path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():assert path.read_bytes()==data,'refuse to overwrite '+str(path)
    else:path.write_bytes(data)
def record(name,value):save(name,(json.dumps(value,indent=2)+'\n').encode())
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()

result={}
for name in ['call-fixed','state-fixed','focused/DeltaBlue','focused/Typescript',
             'selected-call-fixed','selected-state-fixed','selected-focused/DeltaBlue','selected-focused/Typescript']:
    source=objects/name
    for file in ['metadata.json','runs.json','summary.json']:save(name+'/'+file,(source/file).read_bytes())
    logs={p.name:p.read_text() for p in sorted((source/'logs').glob('*.log'))}
    save(name+'/logs.json.gz',gzip.compress((json.dumps(logs,indent=2)+'\n').encode(),mtime=0))
    runs=read(source/'runs.json');summary=read(source/'summary.json');metadata=read(source/'metadata.json')
    changes={}
    if 'focused' not in name:
        for case,variants in summary.items():
            assert len({r['checksum'] for r in runs if r['name']==case})==1
            medians={}
            for variant,data in variants.items():
                values=[r['process_cpu_ms'] for r in runs if r['name']==case and r['variant']==variant]
                assert len(values)==5 and statistics.median(values)==data['process_cpu_ms']['median']
                medians[variant]=statistics.median(values)
            changes[case]={variant:(value/medians['original_'+variant.rsplit('_',1)[1]]-1)*100
                           for variant,value in medians.items()}
    else:
        assert len(runs)==24 and all(r['valid'] and r['returncode']==0 for r in runs)
        assert len(metadata['bytecode_sha256'])==21
        for suite,variants in summary.items():
            if suite=='Score (version 9)':continue
            for variant,data in variants.items():
                assert statistics.median(r['scores'][suite] for r in runs if r['variant']==variant)==data['median']
            changes[suite]={variant:(data['median']/variants['original_'+variant.rsplit('_',1)[1]]['median']-1)*100
                            for variant,data in variants.items()}
    result[name]=changes

for name,source in [('runtime',objects/'final'),('packed',objects/'constants'),('legacy-lanes',objects/'selected'),('adopted',objects/'adopted')]:
    proof=read(source/'proof.json');extra=read(source/'extra-tests.json')
    assert proof['profile']=='off' and not proof['LTO']
    assert proof['handler_optimization']=='O3' and proof['C_optimization']=='O2'
    assert all(t['returncode']==0 for mode in proof['modes'].values() for t in mode['tests'])
    assert len(extra)==24 and all(t['returncode']==0 for t in extra)
    for file in ['proof.json','extra-tests.json']:save(name+'/'+file,(source/file).read_bytes())
for name in ['runtime-derived.patch','constants-packed.patch']:save(name,(objects/name).read_bytes())
save('compiler.log',(objects/'constants-tests.log').read_bytes())
assert 'Ran 131 tests' in (objects/'constants-tests.log').read_text()
proof=read(objects/'adopted/proof.json')
for table in ['C_source_sha256','native_source_sha256']:
    for name,sha in proof[table].items():assert digest(root/name)==sha,name
layout_before=subprocess.check_output(['git','show','e05db22:quickjs-asm-layout.h'],cwd=root)
layout_after=(root/'quickjs-asm-layout.h').read_bytes();marker=b'#ifdef __ASSEMBLER__\n'
assert layout_before.split(marker)[0]==layout_after.split(marker)[0]
for data in [layout_before,layout_after]:
    assert re.fullmatch(rb'(?:#define [^\n]+\n)*#endif\n#endif\n',data.split(marker)[1])

for file in (objects/'probes').glob('*'):
    if file.is_file():save('probes/'+file.name,file.read_bytes())

census=root/'doc/asm/benchmarks/frequency-migration-20261110/octane-opcodes.txt'
counts={m[1]:int(m[2]) for m in re.finditer(r'^aarch64\s+\d+\s+(\w+)\s+(\d+)$',census.read_text(),re.M)}
total=sum(counts.values());frequency={'source':str(census.relative_to(root)),'sha256':digest(census),'total':total}
for key,pattern in [('constants',r'^(push_const|fclosure)'),('calls',r'^(call|tail_call)'),
                    ('arguments',r'^(get_arg|put_arg|set_arg)'),('locals',r'^(get_loc|put_loc|set_loc|inc_loc|dec_loc|add_loc)')]:
    selected={k:v for k,v in counts.items() if re.search(pattern,k)}
    frequency[key]={'opcodes':selected,'count':sum(selected.values()),'percent':100*sum(selected.values())/total}
record('frequency.json',frequency)

evidence={}
for label,source in [('original',root/'.obj-native-repair/live-callee'),('snapshot',root/'.obj-state-loads/final'),
                     ('runtime',objects/'final'),('packed',objects/'constants'),('legacy-lanes',objects/'selected'),('adopted',objects/'adopted')]:
    for mode in ['plain','tos']:
        path=source/mode/'generated';m=read(path/'manifest.json');o=ObjectFile((path/'handlers.o').read_bytes())
        text=subprocess.check_output([tool('llvm-objdump','clang'),'-d','--no-show-raw-insn',str(path/'handlers.o')],text=True)
        if label in ('runtime','packed','legacy-lanes','adopted'):assert not re.search(r'\b[xw]19\b',text)
        starts=sorted(o.symbols['_'+f['name']][0] for f in m['functions']);snippets={}
        for name in ['get_var_ref0','rest','invalid','push_const8','check_ctor']:
            start,section=o.symbols['_qjs_asm_handler_'+name]
            end=min([s for s in starts if s>start]+[o.sections[section].address+o.sections[section].size])
            snippets[name]='\n'.join(line for line in text.splitlines() if
                                    (match:=re.match(r'^\s*([0-9a-f]+):',line)) and start<=int(match[1],16)<end)
        evidence[label+'_'+mode]={'text_bytes':o.sections['__text'].size,'snippets':snippets,
                                 'audit':m['object_audit'],'object_sha256':digest(path/'handlers.o')}
        assert m['object_audit']['normal_calls']==m['object_audit']['returns']==0
        if label=='adopted':
            assert not re.search(r'\bmov\s+x\d+, x27\b',snippets['get_var_ref0'])
            assert 'x27, #0x48' in snippets['get_var_ref0']
            assert m['profile']=='off' and not m['static_branch_hints']
code_proof={}
for mode in ['plain','tos']:
    code_proof[mode]={}
    for file in ['generated/handlers.o','quickjs-asm-aarch64.o','qjs']:
        hashes={}
        for tag,base in [('timed',objects/'constants'),('adopted',objects/'adopted')]:
            obj=ObjectFile((base/mode/file).read_bytes());s=obj.sections['__text']
            hashes[tag]=hashlib.sha256(obj.data[s.offset:s.offset+s.size]).hexdigest()
        assert hashes['timed']==hashes['adopted'],(mode,file)
        code_proof[mode][file]=hashes
record('code-proof.json',code_proof)
record('machine-evidence.json',evidence);record('analysis.json',result)
save('source.patch',subprocess.check_output(['git','diff','f1c2b8b','--','tools/asmgen',
     'quickjs-asm-aarch64.S','quickjs-asm-layout.h','quickjs-asm-values.S.inc'],cwd=root))
print(json.dumps({k:v for k,v in result.items() if k.startswith('selected')},indent=2))
