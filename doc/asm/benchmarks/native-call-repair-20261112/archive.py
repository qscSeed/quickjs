#!/usr/bin/env python3
"""Archive completed repair experiments; never compile or run timed workloads."""
import gzip
import hashlib
import json
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parents[4]
dest = Path(__file__).resolve().parent
objects = root / '.obj-native-repair'


def save(path, content):
    path = dest / path
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        assert path.read_bytes() == content, 'refuse to replace evidence: ' + str(path)
    else:
        path.write_bytes(content)


def copied(source, target):
    save(target, source.read_bytes())


for group in ['frame-facts-micro', 'snapshot-compare', 'cleanup-compare',
              'snapshot-richards', 'cleanup-richards', 'final-full']:
    source = objects / group
    for name in ['metadata.json', 'runs.json', 'summary.json']:
        copied(source / name, group + '/' + name)
    logs = {str(p.relative_to(source)): p.read_text() for p in sorted((source / 'logs').glob('*.log'))}
    save(group + '/logs.json.gz', gzip.compress((json.dumps(logs, indent=2) + '\n').encode(), mtime=0))

for stage in ['frame-facts', 'argv-ssa', 'bytecode-ssa', 'parent-ssa', 'callee-ssa', 'final']:
    copied(objects / stage / 'proof.json', 'builds/' + stage + '.json')
    extra = objects / stage / 'extra-tests.json'
    if extra.exists():
        copied(extra, 'builds/' + stage + '-extra.json')

for name in ['frame-facts-compiler.log', 'argv-ssa-compiler.log', 'cleanup-compiler.log']:
    copied(root / '.obj-native-small' / name, 'checks/' + name)
copied(objects / 'machine-facts.json', 'machine-facts.json')

# Preserve each rejected entry ABI as source text, not as an importable module.
for stage in ['frame-facts', 'argv-ssa']:
    copied(objects / stage / 'native_entry.py.txt', 'source/' + stage + '-native_entry.py.txt')
entry = (objects / 'argv-ssa/native_entry.py.txt').read_text()
entry = entry.replace("('init', (P,I64,I64,I64,I64,I32,P,I32))", "('init', (P,I64,P,I64,I64,I32,P,I32))")
entry = entry.replace('child,fp,ft,rp,rt,argc,argv,copy=', 'child,fp,b,rp,rt,argc,argv,copy=')
entry = entry.replace("parent=p.reg('state');b=p.load(p.cast('inttoptr',fp,P),C['JS_ASM_OBJECT_B'],P);sf=", "parent=p.reg('state');sf=")
entry = entry.replace("p.put(sf,L['frame_function'],(fp,ft))", "p.put(sf,L['frame_function'],(fp,c(-1)))")
entry = entry.replace("p.end('native_frame_allocate',*args,new,copy,kind=kind)", "p.end('native_frame_allocate',*args[:2],b,*args[3:],new,copy,kind=kind)")
entry = entry.replace("'native_frame_allocate':(*PARAMS,P,I32)", "'native_frame_allocate':(I64,I64,P,I64,I64,I32,P,I64,P,I32)")
save('source/bytecode-ssa-native_entry.py.txt', entry.encode())
for stage in ['frame-facts', 'argv-ssa', 'bytecode-ssa']:
    proof = json.loads((objects / stage / 'proof.json').read_text())
    assert hashlib.sha256((dest / ('source/' + stage + '-native_entry.py.txt')).read_bytes()).hexdigest() == proof['native_source_sha256']['tools/asmgen/native_entry.py']
for name in ['native_entry.py', 'native_frame.py', 'native_control.py', 'native_ir.py']:
    copied(objects / 'parent-ssa/source' / name, 'source/parent-ssa-' + name + '.txt')
save('source/accepted.patch', subprocess.check_output([
    'git', 'diff', 'f1013df', '7953c06', '--', 'tools/asmgen', 'tests/test_asm_refcount.c']))

final = json.loads((objects / 'final/proof.json').read_text())
for name, expected in final['native_source_sha256'].items():
    recorded = subprocess.check_output(['git', 'show', '7953c06:' + name], cwd=root)
    assert hashlib.sha256(recorded).hexdigest() == expected, name
proof = dict(implementation_commit='7953c06', branch='refactor/aarch64-llvm-baselines',
             production_changes=['native_entry.py', 'native_frame.py', 'native_control.py', 'native_ir.py'],
             test_sha256=hashlib.sha256((root / 'tests/test_asm_refcount.c').read_bytes()).hexdigest(),
             original_C_source_commit=final['C_source_commit'],
             C_source_sha256=final['C_source_sha256'],
             final_native_sources_match=True, profile='off', LTO=False,
             handler_optimization='O3', C_optimization='O2')
save('source-proof.json', (json.dumps(proof, indent=2) + '\n').encode())
print('Archived complete raw samples, logs, failed alternatives, build/check and source evidence.')
