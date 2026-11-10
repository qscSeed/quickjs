#!/usr/bin/env python3
"""Link O3 handler controls against the exact frozen O2 runtime inputs.

Run from repository root after switching tools/asmgen/compiler.py to O3.
Requires the retained indexed engine objects and paired-overall O2 controls.
Existing output binaries are refused; the native compiler validates its cache.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

root = Path.cwd()
sys.path.insert(0, str(root / 'tools/asmgen'))
from compiler import compile_handlers
from operations import operations

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--mode', choices=('plain', 'tos'), required=True)
p.add_argument('--output-root', type=Path, default=Path('.obj-handlerc-o3'))
a = p.parse_args()
output = a.output_root.resolve() / a.mode
output.mkdir(parents=True, exist_ok=True)
assert not (output / 'runner').exists(), 'refusing to overwrite frozen binaries'
baseline = root / '.obj-handlerc-paired-overall' / a.mode / 'control'
old = json.loads((baseline / 'binary-proof.json').read_text())
files = [Path(name) for name in json.loads((baseline / 'archive-order.json').read_text())]
for path in files:
    assert hashlib.sha256(path.read_bytes()).hexdigest() == old['object_sha256'][str(path)]
contract = json.loads((root / 'tools/asmgen/contract.json').read_text())
manifest = compile_handlers('clang', output / 'generated', operations(), contract, cached=a.mode == 'tos')
assert '-O3' in manifest['command']
assert (output / 'generated/handlers.ll').read_bytes() == (baseline / 'generated/handlers.ll').read_bytes()
assert (output / 'generated/quickjs-asm-generated.S.inc').read_bytes() == (baseline / 'generated/quickjs-asm-generated.S.inc').read_bytes()
files[-1] = output / 'generated/handlers.o'
library = output / 'libquickjs.a'
subprocess.run(['ar', 'rcs', str(library), *map(str, files)], check=True)
libs = [str(library), '-lm', '-lpthread', '-ldl']
subprocess.run(['clang', '-O2', '-Wall', '-Wextra', '-Wno-unused-parameter', '-Werror', '-I.',
                'tools/octane-bytecode.c', *libs, '-o', str(output / 'runner')], check=True)
objects = root / ('.obj-handlerc-indexed-' + a.mode)
subprocess.run(['clang', '-g', str(objects / 'qjs.o'), str(objects / 'repl.o'),
                *libs, '-o', str(output / 'qjs')], check=True)
for name in ('raw', 'js_calls', 'refcount', 'interrupt'):
    subprocess.run(['clang', '-g', str(objects / 'tests' / ('test_asm_' + name + '.o')),
                    *libs, '-o', str(output / name)], check=True)
(output / 'proof.json').write_text(json.dumps({
    'mode': a.mode, 'optimization': 'O3 handlers; frozen O2 C runtime',
    'same_input_ir': True, 'same_bridge_assembly': True,
    'same_non_handler_objects': len(files) - 1,
    'object_sha256': {str(f): hashlib.sha256(f.read_bytes()).hexdigest() for f in files},
    'binary_sha256': {n: hashlib.sha256((output / n).read_bytes()).hexdigest()
                      for n in ('runner', 'qjs', 'raw', 'js_calls', 'refcount', 'interrupt')},
    'O2_baseline': old, 'native_audit': manifest['object_audit'],
    'unwind_audit': manifest['unwind_audit'], 'compile_command': manifest['command'],
    'PGO': False, 'LTO': False, 'tail_duplication': 'LLVM default'
}, indent=2) + '\n')
print(a.mode, manifest['object_audit'])
