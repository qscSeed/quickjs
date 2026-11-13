#!/usr/bin/env python3
"""Compare frozen QuickJS shells on unmodified JetStream 2.2 JS workloads.

Each workload runs in a fresh process, using upstream validation and scoring.
Partial JS results and optional iteration overrides are not official totals.
"""
import argparse
import hashlib
import json
import math
import platform
from pathlib import Path
import statistics
import subprocess
import time


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, value):
    path.write_text(json.dumps(value, indent=2) + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--suite-dir', type=Path, required=True)
    parser.add_argument('--variant', action='append', required=True, help='LABEL=BINARY')
    parser.add_argument('--rounds', type=int, default=3)
    parser.add_argument('--iterations', type=int, help='Omit to retain upstream counts')
    parser.add_argument('--timeout', type=float, default=600)
    parser.add_argument('--case', action='append')
    parser.add_argument('--probe', action='store_true', help='Record failures and continue')
    args = parser.parse_args()
    if args.rounds < 1 or (args.iterations is not None and args.iterations < 5):
        parser.error('positive rounds and at least five iterations required')
    variants = {}
    for item in args.variant:
        label, path = item.split('=', 1)
        if not label.replace('_', '').isalnum() or label in variants:
            parser.error('distinct simple variant labels required')
        variants[label] = Path(path).resolve()
    suite = args.suite_dir.resolve()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    (out / 'logs').mkdir()
    first = next(iter(variants.values()))
    catalog_run = subprocess.run([str(first), '--list'], cwd=suite, capture_output=True, text=True, check=True)
    catalog = json.loads(catalog_run.stdout)
    selected = [p for p in catalog if not p['wasm'] and p['group'] not in ('WorkerTests', 'LuaJSFight')]
    if args.case:
        by_name = {p['name']: p for p in selected}
        if not set(args.case) <= set(by_name) or len(args.case) != len(set(args.case)):
            parser.error('unknown or non-default-JavaScript workload')
        selected = [by_name[name] for name in args.case]
    manifest = json.loads((suite / 'download-manifest.json').read_text())
    for name, info in manifest['files'].items():
        assert digest(suite / name) == info['sha256'], name
    write(out / 'catalog.json', catalog)
    write(out / 'download-manifest.json', manifest)
    meta = dict(started=time.strftime('%Y-%m-%dT%H:%M:%S%z'), platform=platform.platform(),
                suite='JetStream 2.2 JavaScript subset; isolated workload processes',
                rounds=args.rounds, iteration_override=args.iterations, timeout=args.timeout,
                workloads=[p['name'] for p in selected],
                source_sha256=digest(Path(__file__)),
                adapter_sha256=digest(Path(__file__).with_name('jetstream-shell.c')),
                binaries={k: dict(path=str(v), sha256=digest(v),
                                  backend=subprocess.check_output([str(v), '--backend'], text=True).strip())
                          for k, v in variants.items()},
                power_start=subprocess.check_output(['pmset', '-g', 'batt'], text=True),
                thermal_start=subprocess.check_output(['pmset', '-g', 'therm'], text=True))
    write(out / 'metadata.json', meta)
    labels = list(variants)
    runs = []
    for plan in selected:
        for r in range(args.rounds):
            order = labels if r % 2 == 0 else list(reversed(labels))
            for label in order:
                binary = variants[label]
                assert digest(binary) == meta['binaries'][label]['sha256']
                cmd = [str(binary), plan['name']]
                if args.iterations is not None:
                    cmd.append(str(args.iterations))
                start = time.monotonic()
                record = dict(case=plan['name'], variant=label, round=r + 1)
                try:
                    result = subprocess.run(cmd, cwd=suite, capture_output=True, text=True, timeout=args.timeout)
                    text = result.stdout + result.stderr
                    record['returncode'] = result.returncode
                    payloads = [line.split(' ', 1)[1] for line in result.stdout.splitlines()
                                if line.startswith('QJS_JETSTREAM_RESULT ')]
                    payload = json.loads(payloads[0]) if len(payloads) == 1 else None
                    record['payload'] = payload
                    if payload:
                        tests = payload['results']['JetStream2.0']['tests']
                        score = tests[plan['name']]['metrics']['Score']['current'][0]
                        record['score'] = score
                        record['valid'] = (result.returncode == 0 and set(tests) == {plan['name']}
                                           and isinstance(score, (int, float)) and math.isfinite(score) and score > 0
                                           and 'backend=' + meta['binaries'][label]['backend'] in result.stderr)
                    else:
                        record['valid'] = False
                except subprocess.TimeoutExpired as error:
                    text = (error.stdout or b'').decode() + (error.stderr or b'').decode()
                    record.update(valid=False, timeout=True)
                record['elapsed_seconds'] = time.monotonic() - start
                (out / 'logs' / f"{plan['name']}-{r+1}-{label}.log").write_text(text)
                runs.append(record)
                write(out / 'runs.json', runs)
                print(plan['name'], r + 1, label, record.get('score'), record['valid'],
                      round(record['elapsed_seconds'], 2), flush=True)
                if not record['valid'] and not args.probe:
                    raise RuntimeError('invalid run; see retained log')
    summary = {}
    for plan in selected:
        case = plan['name']
        data = [r for r in runs if r['case'] == case]
        if not all(r['valid'] for r in data):
            summary[case] = dict(valid=False)
            continue
        summary[case] = dict(valid=True, variants={})
        for label in labels:
            values = [r['score'] for r in data if r['variant'] == label]
            summary[case]['variants'][label] = dict(median=statistics.median(values), values=values,
                cv_percent=100 * statistics.stdev(values) / statistics.mean(values) if len(values) > 1 else 0)
    common = [k for k, v in summary.items() if v['valid']]
    aggregate = {label: math.exp(statistics.mean(math.log(summary[k]['variants'][label]['median'])
                                                for k in common)) for label in labels} if common else {}
    round_scores = {label: [math.exp(statistics.mean(math.log(next(
        run['score'] for run in runs if run['case'] == case and run['variant'] == label and run['round'] == r))
        for case in common)) for r in range(1, args.rounds + 1)] for label in labels} if common else {}
    write(out / 'summary.json', dict(cases=summary, common_workloads=common,
                                   geomean_of_case_medians=aggregate, per_round_geomeans=round_scores))
    for name, info in manifest['files'].items():
        assert digest(suite / name) == info['sha256'], name
    for label, binary in variants.items():
        assert digest(binary) == meta['binaries'][label]['sha256']
    assert digest(Path(__file__)) == meta['source_sha256']
    assert digest(Path(__file__).with_name('jetstream-shell.c')) == meta['adapter_sha256']
    meta.update(finished=time.strftime('%Y-%m-%dT%H:%M:%S%z'),
                power_end=subprocess.check_output(['pmset', '-g', 'batt'], text=True),
                thermal_end=subprocess.check_output(['pmset', '-g', 'therm'], text=True))
    write(out / 'metadata.json', meta)
    print('geomean of workload medians', aggregate, flush=True)


if __name__ == '__main__':
    main()
