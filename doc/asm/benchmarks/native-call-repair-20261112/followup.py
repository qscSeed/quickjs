#!/usr/bin/env python3
"""Archive the stage/alignment controls and the live-callee fusion validation."""
import gzip
import hashlib
import json
import math
from pathlib import Path
import statistics
import subprocess

here = Path(__file__).resolve().parent
root = here.parents[3]
objects = root / '.obj-native-repair'


def read(path):
    return json.loads(path.read_text())


def save(name, content):
    path = here / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        assert path.read_bytes() == content, 'refuse to replace evidence: ' + str(path)
    else:
        path.write_bytes(content)


def archive_group(source, name):
    for filename in ['metadata.json', 'runs.json', 'summary.json']:
        save(name + '/' + filename, (source / filename).read_bytes())
    logs = {str(p.relative_to(source)): p.read_text() for p in sorted((source / 'logs').glob('*.log'))}
    save(name + '/logs.json.gz', gzip.compress((json.dumps(logs, indent=2) + '\n').encode(), mtime=0))


for suite in ['Crypto', 'PdfJS', 'Richards', 'DeltaBlue']:
    archive_group(objects / 'focused' / suite, 'focused/' + suite)
for group in ['live-micro', 'live-full', 'plain-micro', 'navier-check']:
    archive_group(objects / group, group)
for stage in ['align16', 'align32', 'live-callee']:
    save('builds/' + stage + '.json', (objects / stage / 'proof.json').read_bytes())
save('builds/live-callee-extra.json', (objects / 'live-callee/extra-tests.json').read_bytes())
for mode in ['plain', 'tos']:
    save('live-callee-' + mode + '-machine.txt', (objects / 'live-callee' / (mode + '-call0.txt')).read_bytes())
save('checks/live-callee-compiler.log', (root / '.obj-native-small/live-callee-compiler.log').read_bytes())
save('alignment_control.py.txt', (objects / 'align.py').read_bytes())
save('source/live-callee.patch', subprocess.check_output(['git', 'diff', '7953c06', 'd534f07', '--', 'tools/asmgen'], cwd=root))
save('primary-code-identity.json', (objects / 'primary-code-identity.json').read_bytes())

proof = read(objects / 'live-callee/proof.json')
for name, sha in proof['native_source_sha256'].items():
    assert hashlib.sha256(subprocess.check_output(['git', 'show', 'd534f07:' + name], cwd=root)).hexdigest() == sha, name

results = {'implementation_commit': 'd534f07', 'focused_score_changes_percent': {}}
for suite in ['Crypto', 'PdfJS', 'Richards', 'DeltaBlue']:
    source = here / 'focused' / suite
    runs, summary = read(source / 'runs.json'), read(source / 'summary.json')[suite]
    assert all(r['valid'] and r['returncode'] == 0 for r in runs)
    base = summary['before']['median']
    for variant, item in summary.items():
        assert item['median'] == statistics.median(r['scores'][suite] for r in runs if r['variant'] == variant)
    results['focused_score_changes_percent'][suite] = {v: (d['median'] / base - 1) * 100 for v, d in summary.items()}

micro = read(here / 'live-micro/runs.json')
results['live_micro_cpu_time_changes_percent'] = {}
for case, variants in read(here / 'live-micro/summary.json').items():
    assert len({r['checksum'] for r in micro if r['name'] == case}) == 1
    values = {}
    for variant, recorded in variants.items():
        samples = [r['process_cpu_ms'] for r in micro if r['name'] == case and r['variant'] == variant]
        assert len(samples) == 5 and statistics.median(samples) == recorded['process_cpu_ms']['median']
        values[variant] = statistics.median(samples)
    results['live_micro_cpu_time_changes_percent'][case] = {v: (n / values['before'] - 1) * 100 for v, n in values.items()}

runs = read(here / 'live-full/runs.json')
summary = read(here / 'live-full/summary.json')
metadata = read(here / 'live-full/metadata.json')
assert len(runs) == 8 and all(r['valid'] and r['returncode'] == 0 for r in runs)
assert len(metadata['bytecode_sha256']) == 21
for metric, variants in summary.items():
    for variant, recorded in variants.items():
        samples = [r['scores'][metric] for r in runs if r['variant'] == variant]
        assert len(samples) == 2 and statistics.median(samples) == recorded['median']
results['live_full'] = {}
for mode in ['', '_tos']:
    before, after = 'before' + mode, 'after' + mode
    changes = {metric: (values[after]['median'] / values[before]['median'] - 1) * 100 for metric, values in summary.items()}
    metrics = [k for k in summary if k not in ['SplayLatency', 'Score (version 9)']]
    assert len(metrics) == 16
    results['live_full'][mode or 'plain'] = dict(
        official_before=summary['Score (version 9)'][before]['median'],
        official_after=summary['Score (version 9)'][after]['median'],
        metric_changes_percent=changes,
        diagnostic_16_metric_change_percent=(math.prod(summary[k][after]['median'] / summary[k][before]['median'] for k in metrics)**(1/16)-1)*100)
save('followup-analysis.json', (json.dumps(results, indent=2) + '\n').encode())
additional = {}
for group, metric in [('plain-micro', None), ('navier-check', 'NavierStokes')]:
    runs = read(here / group / 'runs.json')
    summaries = read(here / group / 'summary.json')
    if metric:
        assert all(r['valid'] and r['returncode'] == 0 for r in runs)
        values = {v: statistics.median(r['scores'][metric] for r in runs if r['variant'] == v) for v in summaries[metric]}
        assert all(values[v] == d['median'] for v, d in summaries[metric].items())
        additional[group] = {'median_scores': values, 'score_changes_percent': {v: (n / values['before'] - 1) * 100 for v, n in values.items()}}
    else:
        additional[group] = {}
        for case, variants in summaries.items():
            assert len({r['checksum'] for r in runs if r['name'] == case}) == 1
            values = {v: statistics.median(r['process_cpu_ms'] for r in runs if r['name'] == case and r['variant'] == v) for v in variants}
            additional[group][case] = (values['after'] / values['before'] - 1) * 100
save('additional-analysis.json', (json.dumps(additional, indent=2) + '\n').encode())
print(json.dumps(results['live_full'], indent=2))
print(json.dumps(additional, indent=2))
