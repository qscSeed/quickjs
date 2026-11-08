#!/usr/bin/env python3
"""Compare C/ARM64 interpreters using identical offline Octane bytecode."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import re
import statistics
import subprocess
import threading
import time

EXPECTED = {
    'Richards', 'DeltaBlue', 'Crypto', 'RayTrace', 'EarleyBoyer', 'RegExp',
    'Splay', 'SplayLatency', 'NavierStokes', 'PdfJS', 'Mandreel',
    'MandreelLatency', 'Gameboy', 'CodeLoad', 'Box2D', 'zlib', 'Typescript',
    'Score (version 9)',
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def capture(*command):
    return subprocess.check_output(command, text=True).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('artifact_dir', type=Path)
    parser.add_argument('--rounds', type=int, default=5)
    extra = parser.add_mutually_exclusive_group()
    extra.add_argument('--tos', action='store_true', help='also compare bin/octane-tos')
    extra.add_argument('--baseline-asm', type=Path, help='also compare a frozen earlier ASM binary')
    parser.add_argument('--timeout', type=int, default=1200)
    args = parser.parse_args()
    if args.rounds < 1:
        parser.error('--rounds must be positive')
    root = args.artifact_dir.resolve()
    assert not (root / 'runs.json').exists(), 'preserve existing measurements; use a new artifact directory'
    assert not list((root / 'runtime').iterdir()), 'runtime cwd must be empty'
    manifest = json.loads((root / 'manifest.json').read_text())
    assert len(manifest) == 21
    for name, info in manifest.items():
        assert digest(root / 'bytecode' / name) == info['sha256'], name
    variants = {'c': root / 'bin/octane-c', 'asm': root / 'bin/octane-asm'}
    backends = {'c': 'c', 'asm': 'aarch64-asm', 'tos': 'aarch64-asm-tos', 'before': 'aarch64-asm'}
    if args.tos:
        variants['tos'] = root / 'bin/octane-tos'
    if args.baseline_asm:
        variants['before'] = args.baseline_asm.resolve()
    for variant, binary in variants.items():
        assert capture(str(binary), '--backend') == backends[variant]
    engine = Path(__file__).resolve().parent.parent
    sources = [engine / name for name in ('quickjs.c', 'quickjs.h', 'quickjs-opcode.h', 'quickjs-interpreter.inc')]
    sources += sorted(engine.glob('quickjs-asm*'))
    metadata = {
        'started': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
        'platform': platform.platform(), 'cpu': capture('sysctl', '-n', 'machdep.cpu.brand_string'),
        'compiler': capture('clang', '--version'), 'rounds': args.rounds,
        'power_start': capture('pmset', '-g', 'batt'),
        'thermal_start': capture('pmset', '-g', 'therm'),
        'engine_commit': capture('git', '-C', str(engine), 'rev-parse', 'HEAD'),
        'source_sha256': {p.name: digest(p) for p in sources},
        'runner_source_sha256': digest(engine / 'tools/octane-bytecode.c'),
        'binaries': {key: {'path': str(p), 'sha256': digest(p), 'bytes': p.stat().st_size}
                     for key, p in variants.items()},
        'mode': 'all 21 Octane files, including base.js and run.js, loaded from serialized bytecode',
        'same_bytecode_for_both': True, 'manifest': manifest,
        'optimization': '-O2 for both C runtime and loader; no trace, sanitizer or LTO',
        'stack_size_bytes': 8 * 1024 * 1024, 'runtime_cwd': str(root / 'runtime'),
        'timer': 'CLOCK_MONOTONIC, milliseconds, exposed as performance.now()',
        'warmup': 'unmodified Octane defaults, fresh process per run',
        'dynamic_eval': 'unmodified eval/new Function inside workloads remain enabled',
        'comparison': 'ASM/C score ratio; higher scores are better; compare medians of fresh processes',
    }
    (root / 'metadata.json').write_text(json.dumps(metadata, indent=2) + '\n')
    records = []
    for round_id in range(1, args.rounds + 1):
        if len(variants) > 2:
            labels = list(variants)
            offset = (round_id - 1) % len(labels)
            order = labels[offset:] + labels[:offset]
        else:
            order = ['c', 'asm'] if round_id % 2 else ['asm', 'c']
        for variant in order:
            # Check artifacts have not changed between serial runs.
            assert digest(variants[variant]) == metadata['binaries'][variant]['sha256']
            command = [str(variants[variant]), '--run', str(root / 'bytecode')]
            print(f'ROUND {round_id}/{args.rounds}: {variant}', flush=True)
            scores = {}
            start = time.monotonic()
            with (root / 'logs' / f'{round_id:02}-{variant}.log').open('w') as log:
                process = subprocess.Popen(command, cwd=root / 'runtime', stdout=subprocess.PIPE,
                                           stderr=subprocess.STDOUT, text=True,
                                           env={**os.environ, 'TZ': 'UTC'})
                deadline = threading.Timer(args.timeout, process.kill)
                deadline.start()
                lines = []
                try:
                    for line in process.stdout:
                        lines.append(line)
                        log.write(line)
                        log.flush()
                        print(line.rstrip(), flush=True)
                        match = re.fullmatch(r'(.+): ([0-9]+(?:\.[0-9]+)?)\s*', line)
                        if match:
                            scores[match[1]] = float(match[2])
                    code = process.wait()
                finally:
                    deadline.cancel()
                    if process.poll() is None:
                        process.kill()
                        process.wait()
            marker = ('backend=' + backends[variant] +
                      ' bytecode_files_loaded=21 source_files_loaded=0\n')
            valid = code == 0 and set(scores) == EXPECTED and marker in lines
            records.append({'round': round_id, 'variant': variant, 'command': command,
                            'returncode': code, 'elapsed_seconds': time.monotonic() - start,
                            'scores': scores, 'valid': valid})
            (root / 'runs.json').write_text(json.dumps(records, indent=2) + '\n')
            if not valid:
                raise RuntimeError(f'invalid run: exit={code}, missing={EXPECTED-set(scores)}; inspect log')
    for name, info in manifest.items():
        assert digest(root / 'bytecode' / name) == info['sha256'], name
    metadata['finished'] = time.strftime('%Y-%m-%dT%H:%M:%S%z')
    metadata['power_end'] = capture('pmset', '-g', 'batt')
    metadata['thermal_end'] = capture('pmset', '-g', 'therm')
    (root / 'metadata.json').write_text(json.dumps(metadata, indent=2) + '\n')
    summary = {}
    for name in sorted(EXPECTED):
        values = {variant: [r['scores'][name] for r in records if r['variant'] == variant]
                  for variant in variants}
        medians = {variant: statistics.median(v) for variant, v in values.items()}
        summary[name] = {'c_median': medians['c'], 'asm_median': medians['asm'],
                         'asm_over_c': medians['asm'] / medians['c'],
                         'change_percent': (medians['asm'] / medians['c'] - 1) * 100,
                         'values': values,
                         'cv_percent': {v: statistics.stdev(x) / statistics.mean(x) * 100
                                        if len(x) > 1 else 0 for v, x in values.items()}}
        if args.tos:
            summary[name].update(tos_median=medians['tos'],
                                 tos_over_c=medians['tos'] / medians['c'],
                                 tos_over_asm=medians['tos'] / medians['asm'])
        if args.baseline_asm:
            summary[name].update(before_median=medians['before'],
                                 before_over_c=medians['before'] / medians['c'],
                                 asm_over_before=medians['asm'] / medians['before'])
    summary['aggregate'] = {
        'geomean_of_median_score_ratios': math.exp(statistics.mean(
            math.log(v['asm_over_c']) for k, v in summary.items() if k != 'Score (version 9)')),
        'median_process_seconds': {v: statistics.median(r['elapsed_seconds'] for r in records
                                                       if r['variant'] == v) for v in variants},
    }
    if args.tos:
        summary['aggregate']['tos_geomean_over_asm'] = math.exp(statistics.mean(
            math.log(v['tos_over_asm']) for k, v in summary.items()
            if k not in ('aggregate', 'Score (version 9)')))
    if args.baseline_asm:
        summary['aggregate']['asm_geomean_over_before'] = math.exp(statistics.mean(
            math.log(v['asm_over_before']) for k, v in summary.items()
            if k not in ('aggregate', 'Score (version 9)')))
    (root / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    rows = ['| Benchmark | C median | ASM median | ASM/C | Change |' +
            (' TOS median | TOS/ASM |' if args.tos else
             ' Earlier ASM median | ASM/earlier |' if args.baseline_asm else ''),
            '| --- | ---: | ---: | ---: | ---: |' +
            (' ---: | ---: |' if args.tos or args.baseline_asm else '')]
    for name in sorted(EXPECTED):
        result = summary[name]
        row = (f"| {name} | {result['c_median']:g} | {result['asm_median']:g} | "
               f"{result['asm_over_c']:.3f}x | {result['change_percent']:+.1f}% |")
        if args.tos:
            row += f" {result['tos_median']:g} | {result['tos_over_asm']:.3f}x |"
        if args.baseline_asm:
            row += f" {result['before_median']:g} | {result['asm_over_before']:.3f}x |"
        rows.append(row)
    (root / 'comparison.md').write_text('\n'.join(rows) + '\n')
    print('\n'.join(rows), flush=True)


if __name__ == '__main__':
    main()
