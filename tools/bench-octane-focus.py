#!/usr/bin/env python3
"""Serial fixed-work bytecode comparisons; these are not official Octane scores."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import statistics
import subprocess
import time


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('artifact_dir', type=Path)
    p.add_argument('--variants', nargs='+', default=['c', 'asm'])
    p.add_argument('--tos-variants', nargs='*', default=[],
                   help='variants expected to use the stack-cache backend')
    p.add_argument('--rounds', type=int, default=5)
    p.add_argument('--tag', required=True)
    p.add_argument('--bytecode-dir', type=Path, required=True)
    a = p.parse_args()
    if a.rounds < 1 or len(set(a.variants)) != len(a.variants):
        p.error('positive rounds and distinct variants required')
    if not set(a.tos_variants) <= set(a.variants) or 'c' in a.tos_variants:
        p.error('TOS variants must be listed assembly variants')
    if not all(re.fullmatch(r'[a-zA-Z0-9_-]+', x) for x in [a.tag, *a.variants]):
        p.error('tag and variants must be simple names')
    root, bc = a.artifact_dir.resolve(), a.bytecode_dir.resolve()
    output = root / a.tag
    output.mkdir()  # Never overwrite a previous phase.
    (output / 'logs').mkdir()
    binaries = {v: root / f'bin/focus-{v}' for v in a.variants}
    metadata = dict(started=time.strftime('%Y-%m-%dT%H:%M:%S%z'),
                    mode=__doc__, platform=platform.platform(), rounds=a.rounds,
                    variants=a.variants, tos_variants=a.tos_variants,
                    binary_sha256={v: digest(b) for v, b in binaries.items()},
                    bytecode_sha256={f.name: digest(f) for f in bc.glob('*.qbc')},
                    power_start=subprocess.check_output(['pmset', '-g', 'batt'], text=True),
                    thermal_start=subprocess.check_output(['pmset', '-g', 'therm'], text=True))
    (output / 'metadata.json').write_text(json.dumps(metadata, indent=2) + '\n')
    records = []
    for suite in ('richards', 'typescript'):
        for i in range(a.rounds):
            offset = i % len(a.variants)
            order = a.variants[offset:] + a.variants[:offset]
            for v in order:
                assert digest(binaries[v]) == metadata['binary_sha256'][v]
                count, warmup = ('1000', '30') if suite == 'richards' else ('2', '1')
                cmd = [str(binaries[v]), str(bc), suite, count, warmup, str(output / 'ready')]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=180,
                                        env={**os.environ, 'TZ': 'UTC'})
                (output / f'logs/{suite}-{i+1}-{v}.log').write_text(result.stdout + result.stderr)
                fields = dict(x.split('=', 1) for x in result.stdout.strip().split())
                assert result.returncode == 0 and fields['success'] == '1', result
                assert fields['source_files_loaded'] == '0'
                assert int(fields['bytecode_files_loaded']) == (2 if suite == 'richards' else 4)
                assert fields['backend'] == ('c' if v == 'c' else
                    'aarch64-asm-tos' if v in a.tos_variants else 'aarch64-asm')
                records.append(dict(suite=suite, round=i+1, variant=v, command=cmd,
                                    ns_per_iteration=float(fields['ns_per_iteration'])))
                (output / 'runs.json').write_text(json.dumps(records, indent=2) + '\n')
                print(suite, i+1, v, fields['ns_per_iteration'], flush=True)
    summary = {}
    for suite in ('richards', 'typescript'):
        values = {v: [r['ns_per_iteration'] for r in records
                      if r['suite'] == suite and r['variant'] == v] for v in a.variants}
        med = {v: statistics.median(x) for v, x in values.items()}
        summary[suite] = {v: dict(ns_per_iteration=med[v], values=values[v],
                                 speed_over={b: med[b] / med[v] for b in a.variants},
                                 cv_percent=statistics.stdev(values[v]) / statistics.mean(values[v])*100
                                 if len(values[v]) > 1 else 0) for v in a.variants}
    for f in bc.glob('*.qbc'):
        assert digest(f) == metadata['bytecode_sha256'][f.name]
    (output / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    metadata.update(finished=time.strftime('%Y-%m-%dT%H:%M:%S%z'),
                    power_end=subprocess.check_output(['pmset', '-g', 'batt'], text=True),
                    thermal_end=subprocess.check_output(['pmset', '-g', 'therm'], text=True))
    (output / 'metadata.json').write_text(json.dumps(metadata, indent=2) + '\n')


if __name__ == '__main__':
    main()
