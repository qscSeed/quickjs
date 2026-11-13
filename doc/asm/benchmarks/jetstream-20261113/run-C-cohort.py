#!/usr/bin/env python3
"""After the four-way timings finish, build original C and run a fresh cohort.

Run from the engine worktree. This never compiles during the preceding timings.
The already frozen current plain/cache binaries are reused unchanged.
"""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run(command, **kwargs):
    return subprocess.run(list(map(str, command)), check=True, capture_output=True, text=True, **kwargs)


root = Path.cwd()
data = root / '.obj-jetstream'
first = data / 'comparison'
while not (first / 'summary.json').exists() or 'finished' not in json.loads((first / 'metadata.json').read_text()):
    time.sleep(2)
first_runs = json.loads((first / 'runs.json').read_text())
assert len(first_runs) == 648 and all(r['valid'] for r in first_runs)
assert not (data / 'C-comparison').exists(), 'never overwrite timing evidence'

build = data / 'C-original'
source_proof = json.loads((build / 'source-proof.json').read_text())
assert digest(build / 'quickjs.c') == source_proof['quickjs.c_sha256']
for name, sha in source_proof['matching_support_sources'].items():
    assert digest(root / name) == sha, name
version = (root / 'VERSION').read_text().strip()
flags = ['-g', '-O2', '-fwrapv', '-funsigned-char', '-D_GNU_SOURCE',
         '-DCONFIG_VERSION="' + version + '"', '-DCONFIG_TEMPORAL_INTL', '-I.']
library = build / 'libquickjs.a'
library_parent = data.parent / '.obj-entry-frame/parent-final/plain/libquickjs.a'
shutil.copy2(library_parent, library)
run(['ar', 'd', library, 'quickjs-asm-aarch64.o', 'handlers.o'])
run(['clang', *flags, '-c', build / 'quickjs.c', '-o', build / 'quickjs.o'])
run(['ar', 'r', library, build / 'quickjs.o'])
binary = data / 'frozen' / 'c_original'.ljust(16, '_')
adapter_flags = ['-O2', '-Wall', '-Wextra', '-Wno-unused-parameter', '-Werror']
run(['clang', *adapter_flags, 'tools/jetstream-shell.c', library,
     '-lm', '-lpthread', '-ldl', '-o', binary])
assert run([binary, '--backend']).stdout.strip() == 'c'
symbols = run(['nm', '-g', binary]).stdout
assert '_js_asm_run' not in symbols and '_qjs_bc_' not in symbols
assert '__llvm_profile' not in symbols
smoke = run([binary, 'Air', '8'], cwd=data / 'suite')
assert 'QJS_JETSTREAM_RESULT ' in smoke.stdout
(build / 'Air-smoke.log').write_text(smoke.stdout + smoke.stderr)
proof = dict(source_proof, core_flags=flags, adapter_flags=adapter_flags,
             adapter_sha256=digest(root / 'tools/jetstream-shell.c'),
             support_library=str(library_parent), support_library_sha256=digest(library_parent),
             library_sha256=digest(library), object_sha256=digest(build / 'quickjs.o'),
             binary=str(binary), binary_sha256=digest(binary), backend='c',
             removed_assembly_members=['quickjs-asm-aarch64.o', 'handlers.o'],
             assembly_symbols_absent=True, profile_symbols_absent=True,
             smoke='Air, 8 iterations, upstream validation passed',
             built=time.strftime('%Y-%m-%dT%H:%M:%S%z'))
(build / 'build-proof.json').write_text(json.dumps(proof, indent=2) + '\n')

plan = json.loads((data / 'timing-plan.json').read_text())
frozen = json.loads((data / 'build-proof.json').read_text())
command = ['python3', 'tools/bench-jetstream.py', str(data / 'C-comparison'),
           '--suite-dir', str(data / 'suite'), '--rounds', '3', '--iterations', '8', '--timeout', '180',
           '--variant', 'original_c=' + str(binary)]
for label in ('current_plain', 'current_tos'):
    info = frozen['variants'][label]
    assert digest(info['timing_binary']) == info['binary_sha256']
    assert len(info['timing_binary']) == len(str(binary))
    command += ['--variant', label + '=' + info['timing_binary']]
for case in plan['cases']:
    command += ['--case', case]
(data / 'C-command.json').write_text(json.dumps(command, indent=2) + '\n')
print('First comparison complete; original C built, starting 486 fresh comparison runs.', flush=True)
with (data / 'C-comparison.log').open('w') as output:
    subprocess.run(command, stdout=output, stderr=subprocess.STDOUT, check=True)
print('Original C cohort complete.', flush=True)
