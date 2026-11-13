"""Connect rebuilt defaults to measured controls without retiming identical code."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
sys.path.insert(0,'tools/asmgen')
from objectfile import ObjectFile

out=Path('.obj-mainline-default-20261114')
objdump='/Library/Developer/CommandLineTools/usr/bin/llvm-objdump'
digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()

def relocations(path,sections):
    result={};current=None
    for line in subprocess.check_output([objdump,'-r',str(path)],text=True).splitlines():
        if line.startswith('RELOCATION RECORDS FOR ['):
            current=line.split('[',1)[1].split(']',1)[0]
            if current in sections:result[current]=[]
        elif current in sections and line.strip():
            result[current].append(line.strip())
    return result

def identity(before,after):
    a,b=[ObjectFile(Path(p).read_bytes()) for p in (before,after)]
    sections={n for n in a.sections if not n.startswith('__debug')}
    assert sections=={n for n in b.sections if not n.startswith('__debug')}
    for n in sections:
        x,y=a.sections[n],b.sections[n]
        assert (x.size,x.address)==(y.size,y.address),(before,n,'size/address')
        if x.offset==0 and x.size:
            assert y.offset==0,(before,n,'zero-fill')
        else:
            assert a.data[x.offset:x.offset+x.size]==b.data[y.offset:y.offset+y.size],(before,n,'bytes')
    symbols=lambda obj:{name:value for name,value in obj.symbols.items() if value[1] in sections}
    assert symbols(a)==symbols(b),(before,'runtime symbols')
    assert relocations(before,sections)==relocations(after,sections),(before,'runtime relocations')
    return {'before':str(before),'after':str(after),'non_debug_section_bytes_sizes_addresses_equal':True,
            'runtime_symbols_equal':True,'runtime_relocations_equal':True,'sections':sorted(sections),
            'before_sha256':digest(before),'after_sha256':digest(after)}

record={'defaults':{},'opt_in':None,'unmodified_support_archive_members':{}}
for mode in ('plain','tos'):
    before=Path('.obj-mainline-repair-20261114/extended')/mode
    after=out/'final'/mode
    record['defaults'][mode]={name:identity(before/name,after/name) for name in
                              ('generated/handlers.o','quickjs.o','quickjs-asm-aarch64.o','runner')}
    manifest=json.loads((after/'generated/manifest.json').read_text())
    assert not manifest['captured_branch_fusion'] and not manifest['inline_compact_calls']
    assert manifest['generated_runtime_handlers']==250 and manifest['remaining_runtime_handlers']==0
    assert manifest['extra_runtime_calls']==0 and manifest['object_audit']['normal_calls']==0
    a,b=before/'libquickjs.a',after/'libquickjs.a'
    members=lambda p:subprocess.check_output(['ar','-t',str(p)],text=True).splitlines()
    assert members(a)==members(b)
    # Archive indexes encode member file offsets, including debug-only size
    # changes. Compare actual support objects; linked runtime identity above
    # independently checks that the rebuilt index resolves the same code.
    support=[n for n in members(a) if not n.startswith('__.SYMDEF') and
             n not in ('quickjs.o','quickjs-asm-aarch64.o','handlers.o')]
    for name in support:
        assert subprocess.check_output(['ar','-p',str(a),name])==subprocess.check_output(['ar','-p',str(b),name]),name
    record['unmodified_support_archive_members'][mode]=support
record['opt_in']=identity(Path('.obj-fusion-miss-20261114/peek-first/tos/generated/handlers.o'),out/'opt-in/handlers.o')
record['primary_plain_timed_runner']=identity(Path('.obj-mainline-fusion-20261114/final/plain/runner'),out/'final/plain/runner')
record['runtime_source_matches_port']=digest('quickjs.c')=='ff9019a76dadfcb5ba5d729be5283b3489f84528bb708bcf167e032624e4efba'
assert record['runtime_source_matches_port']
(out/'identity.json').write_text(json.dumps(record,indent=2)+'\n')
print('Both rebuilt defaults match measured repaired controls; opt-in matches timed opcode-first experiment.')
