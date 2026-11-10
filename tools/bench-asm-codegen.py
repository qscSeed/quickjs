#!/usr/bin/env python3
"""Serial comparisons of frozen ASM binaries using the existing Octane bytecode runner."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import platform
import re
import statistics
import subprocess
import time

SPEC = importlib.util.spec_from_file_location('octane', Path(__file__).with_name('bench-octane-bytecode.py'))
OCTANE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(OCTANE)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('output', type=Path)
    p.add_argument('--bytecode-dir', type=Path, required=True)
    p.add_argument('--plain', action='append', default=[], metavar='NAME=BINARY')
    p.add_argument('--cached', action='append', default=[], metavar='NAME=BINARY')
    p.add_argument('--rounds', type=int, default=3)
    p.add_argument('--order', choices=('rotate', 'alternate'), default='rotate',
                   help='rotate the starting variant, or alternate forward/reverse order')
    p.add_argument('--suite', help='time one registered suite; keep all 21 bytecode loads')
    a = p.parse_args()
    variants = {}
    for backend, items in [('aarch64-asm', a.plain), ('aarch64-asm-tos', a.cached)]:
        for item in items:
            name, binary = item.split('=', 1)
            if not re.fullmatch(r'[a-zA-Z0-9_-]+', name) or name in variants:
                p.error('variant names must be distinct simple names')
            variants[name] = (Path(binary).resolve(), backend)
    if len(variants) < 2 or a.rounds < 1:
        p.error('at least two variants and positive rounds required')
    a.output.mkdir(parents=True)  # Never overwrite evidence.
    root, bc = a.output.resolve(), a.bytecode_dir.resolve()
    (root/'logs').mkdir()
    (root/'runtime').mkdir()
    for binary, backend in variants.values():
        assert subprocess.check_output([str(binary),'--backend'],text=True).strip() == backend
    labels = list(variants)
    orders = []
    for i in range(a.rounds):
        if a.order == 'alternate':
            orders.append(labels if i % 2 == 0 else list(reversed(labels)))
        else:
            orders.append(labels[i % len(labels):]+labels[:i % len(labels)])
    engine = Path(__file__).resolve().parent.parent
    sources = [engine/'quickjs.c', engine/'quickjs.h', engine/'quickjs-opcode.h',
               engine/'quickjs-interpreter.inc', engine/'Makefile', *engine.glob('quickjs-asm*'),
               *engine.glob('tools/asmgen/*.py'), engine/'tools/asmgen/contract.json']
    metadata = dict(runner_source_sha256=OCTANE.digest(engine/'tools/octane-bytecode.c'),
                    comparison_source_sha256=OCTANE.digest(Path(__file__)),
                    engine_commit=subprocess.check_output(['git','-C',str(engine),'rev-parse','HEAD'],text=True).strip(),
                    source_sha256={str(f.relative_to(engine)):OCTANE.digest(f) for f in sources},
                    started=time.strftime('%Y-%m-%dT%H:%M:%S%z'), platform=platform.platform(),
                    mode=__doc__, rounds=a.rounds, suite=a.suite, order=a.order, execution_order=orders,
                    binaries={n:dict(path=str(b),backend=k,sha256=OCTANE.digest(b)) for n,(b,k) in variants.items()},
                    bytecode_sha256={f.name:OCTANE.digest(f) for f in bc.glob('*.qbc')},
                    power_start=subprocess.check_output(['pmset','-g','batt'],text=True),
                    thermal_start=subprocess.check_output(['pmset','-g','therm'],text=True))
    assert len(metadata['bytecode_sha256']) == 21
    (root/'metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
    runs = []
    for i, order in enumerate(orders):
        for name in order:
            binary,backend = variants[name]
            assert OCTANE.digest(binary) == metadata['binaries'][name]['sha256']
            start = time.monotonic()
            command=[str(binary),'--run',str(bc)]
            if a.suite:command+=['--suite',a.suite]
            result = subprocess.run(command,cwd=root/'runtime',
                                    capture_output=True,text=True,timeout=1200,
                                    env={**os.environ,'TZ':'UTC'})
            (root/f'logs/{i+1}-{name}.log').write_text(result.stdout+result.stderr)
            scores = {m[1]:float(m[2]) for m in re.finditer(r'^(.+): ([0-9]+(?:\.[0-9]+)?)\s*$',result.stdout,re.M)}
            expected=OCTANE.EXPECTED if not a.suite else {a.suite,'Score (version 9)'}
            if a.suite in ('Splay','Mandreel'):expected.add(a.suite+'Latency')
            valid = (result.returncode == 0 and set(scores) == expected and
                     (not a.suite or f'selected_suite={a.suite}' in result.stderr) and
                     f'backend={backend} bytecode_files_loaded=21 source_files_loaded=0' in result.stdout+result.stderr)
            runs.append(dict(round=i+1,variant=name,scores=scores,valid=valid,returncode=result.returncode,
                             elapsed_seconds=time.monotonic()-start))
            (root/'runs.json').write_text(json.dumps(runs,indent=2)+'\n')
            if not valid:
                raise RuntimeError(f'invalid Octane run: {name}; inspect logs')
            print(i+1,name,scores['Score (version 9)'],flush=True)
    for filename,sha in metadata['bytecode_sha256'].items():
        assert OCTANE.digest(bc/filename) == sha
    summary = {}
    for suite in sorted(runs[0]['scores']):
        values = {n:[r['scores'][suite] for r in runs if r['variant']==n] for n in variants}
        med = {n:statistics.median(v) for n,v in values.items()}
        summary[suite] = {n:dict(median=med[n],values=values[n],ratio={b:med[n]/med[b] for b in variants},
                                 cv_percent=statistics.stdev(values[n])/statistics.mean(values[n])*100
                                 if len(values[n])>1 else 0) for n in variants}
    (root/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    metadata.update(finished=time.strftime('%Y-%m-%dT%H:%M:%S%z'),
                    power_end=subprocess.check_output(['pmset','-g','batt'],text=True),
                    thermal_end=subprocess.check_output(['pmset','-g','therm'],text=True))
    (root/'metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')


if __name__ == '__main__':
    main()
