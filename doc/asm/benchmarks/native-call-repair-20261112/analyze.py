#!/usr/bin/env python3
"""Recompute repair results from archived samples, preserving every metric."""
import gzip
import json
import math
from pathlib import Path
import statistics

here = Path(__file__).resolve().parent


def read(path):
    return json.loads((here / path).read_text())


def percent(a, b):
    return (a / b - 1) * 100


result = {'micro_time_changes_percent': {}, 'score_changes_percent': {}}
for group in ['frame-facts-micro', 'snapshot-compare', 'cleanup-compare']:
    runs = read(group + '/runs.json')
    summary = read(group + '/summary.json')
    metadata = read(group + '/metadata.json')
    assert metadata['iterations'] == 20000000 and metadata['rounds'] == 5
    result['micro_time_changes_percent'][group] = {}
    for case, variants in summary.items():
        assert len({r['checksum'] for r in runs if r['name'] == case}) == 1
        values = {}
        for label, data in variants.items():
            samples = [r['process_cpu_ms'] for r in runs if r['name'] == case and r['variant'] == label]
            assert len(samples) == 5
            values[label] = statistics.median(samples)
            assert values[label] == data['process_cpu_ms']['median']
        result['micro_time_changes_percent'][group][case] = {
            label: percent(value, values['before']) for label, value in values.items()}

for group in ['snapshot-richards', 'cleanup-richards', 'final-full']:
    runs = read(group + '/runs.json')
    summary = read(group + '/summary.json')
    metadata = read(group + '/metadata.json')
    assert len(metadata['bytecode_sha256']) == 21
    assert all(r['valid'] and r['returncode'] == 0 for r in runs)
    logs = json.loads(gzip.decompress((here / group / 'logs.json.gz').read_bytes()))
    assert len(logs) == len(runs)
    values = {}
    for label in metadata['binaries']:
        selected = [r for r in runs if r['variant'] == label]
        assert len(selected) == metadata['rounds']
        values[label] = {}
        for metric in summary:
            median = statistics.median(r['scores'][metric] for r in selected)
            assert median == summary[metric][label]['median']
            values[label][metric] = median
    control = {v: 'before_tos' if v.endswith('_tos') else 'before' for v in values}
    result['score_changes_percent'][group] = {
        label: {metric: percent(value, values[control[label]][metric]) for metric, value in metrics.items()}
        for label, metrics in values.items()}
    if group == 'final-full':
        result['full_official_score_medians'] = {v: d['Score (version 9)'] for v, d in values.items()}
        diagnostics = {}
        for mode in ['', '_tos']:
            after, before, reference = ['after' + mode, 'before' + mode, 'reference' + mode]
            metrics = [m for m in summary if m not in ['Score (version 9)', 'SplayLatency']]
            assert len(metrics) == 16
            diagnostics[mode or 'plain'] = dict(
                official_vs_before_percent=percent(values[after]['Score (version 9)'], values[before]['Score (version 9)']),
                official_vs_reference_percent=percent(values[after]['Score (version 9)'], values[reference]['Score (version 9)']),
                diagnostic_remaining_16_vs_before_percent=(math.prod(values[after][m] / values[before][m] for m in metrics)**(1/16)-1)*100,
                diagnostic_remaining_16_vs_reference_percent=(math.prod(values[after][m] / values[reference][m] for m in metrics)**(1/16)-1)*100)
        result['full_diagnostics_not_official_scores'] = diagnostics

path = here / 'analysis.json'
content = json.dumps(result, indent=2) + '\n'
if path.exists():
    assert path.read_text() == content
else:
    path.write_text(content)
print(json.dumps(result.get('full_official_score_medians'), indent=2))
print(json.dumps(result.get('full_diagnostics_not_official_scores'), indent=2))
