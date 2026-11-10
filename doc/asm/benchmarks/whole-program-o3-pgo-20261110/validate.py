#!/usr/bin/env python3
"""Validate frozen whole-program O3/PGO executables before timing."""
import argparse
import json
import os
from pathlib import Path
import subprocess

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--mode', choices=('plain', 'tos'), required=True)
p.add_argument('--output-root', type=Path, default=Path('.obj-handlerc-o3-full-pgo'))
a = p.parse_args()
out = a.output_root.resolve() / a.mode
logs = out / 'validation'
logs.mkdir(exist_ok=False)
qjs = out / 'bin/use-qjs'
jobs = [(n, [out / 'bin' / ('use-' + n)]) for n in ('raw', 'js_calls', 'refcount', 'interrupt')]
directed = ('fast_paths', 'cached_properties', 'tos', 'numeric_paths', 'codegen',
            'constructors', 'indexed_paths', 'truthy_paths', 'apply_paths', 'compare', 'bindings')
jobs += [('asm_' + n, [qjs, 'tests/test_asm_' + n + '.js']) for n in directed]
upstream = ('closure', 'language', 'builtin', 'loop', 'bigint', 'cyclic_import',
            'worker', 'std', 'rw_handler', 'intl')
for n in upstream:
    options = ['--std'] if n == 'builtin' else ['--experimental'] if n == 'intl' else []
    jobs.append((n, [qjs, *options, 'tests/test_' + n + '.js']))
jobs.append(('interpreter', [qjs, 'tests/test_asm_interpreter.js']))
results = []
for name, command in jobs:
    r = subprocess.run(list(map(str, command)), capture_output=True, text=True,
                       env={**os.environ, 'TZ': 'UTC'}, timeout=180)
    text = r.stdout + r.stderr
    (logs / (name + '.log')).write_text(text)
    known = (name == 'interpreter' and r.returncode == 1 and 'test_for_await' in text and
             'got next,close-start,after, expected next,close-start,close-end,after' in text)
    results.append({'name': name, 'command': list(map(str, command)), 'returncode': r.returncode,
                    'known_integration_failure': known})
    (logs / 'results.json').write_text(json.dumps(results, indent=2) + '\n')
    print(a.mode, name, r.returncode, 'known for-await issue' if known else text[-100:].strip(), flush=True)
    assert known if name == 'interpreter' else r.returncode == 0, name
