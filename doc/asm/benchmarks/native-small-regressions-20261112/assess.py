#!/usr/bin/env python3
"""Verify archived raw samples and recompute assessment.json without timing."""
import hashlib
import json
import statistics
from pathlib import Path

here = Path(__file__).resolve().parent


def read(name):
    return json.loads((here / name).read_text())


def change(current, alternative):
    return (alternative / current - 1) * 100


assessment = read('assessment.json')
groups = ['pilot', 'fixed-work', 'direct-entry-work', 'layout-control-work', 'known-work']
for group in groups:
    runs = read(group + '/runs.json')
    summary = read(group + '/summary.json')
    metadata = read(group + '/metadata.json')
    assert metadata['source_sha256'] == hashlib.sha256((here / 'micro.js').read_bytes()).hexdigest()
    for case, variants in summary.items():
        selected = [r for r in runs if r['name'] == case]
        assert len({r['checksum'] for r in selected}) == 1
        for variant, fields in variants.items():
            samples = [r for r in selected if r['variant'] == variant]
            assert len(samples) == metadata['rounds']
            for metric, recorded in fields.items():
                values = [r[metric] for r in samples]
                assert recorded['samples'] == values
                assert recorded['median'] == statistics.median(values)
    if group in assessment['fixed_work']:
        for case, recorded in assessment['fixed_work'][group].items():
            before = summary[case]['before']['process_cpu_ms']['median']
            after = summary[case]['after']['process_cpu_ms']['median']
            assert recorded == dict(before_cpu_ms=before, after_cpu_ms=after,
                                    time_change_percent=change(before, after))
    for alternative in ['direct_entry', 'known_compact', 'known_prefix']:
        key = group + '-' + alternative
        if key not in assessment['counterfactuals']:
            continue
        control = 'padded' if group == 'layout-control-work' else 'after'
        # Variant labels are deliberately retained exactly as measured.
        if group == 'layout-control-work':
            control = 'layout_control' if 'layout_control' in next(iter(summary.values())) else control
        for case, recorded in assessment['counterfactuals'][key].items():
            current = summary[case][control]['process_cpu_ms']['median']
            candidate = summary[case][alternative]['process_cpu_ms']['median']
            assert recorded == dict(current_cpu_ms=current, alternative_cpu_ms=candidate,
                                    time_change_percent=change(current, candidate))

richards = read('richards-check/runs.json')
reference = statistics.median(r['scores']['Richards'] for r in richards if r['variant'] == 'before')
for variant, recorded in assessment['Richards'].items():
    selected = [r for r in richards if r['variant'] == variant]
    assert len(selected) == 5 and all(r['valid'] and r['returncode'] == 0 for r in selected)
    values = [r['scores']['Richards'] for r in selected]
    median = statistics.median(values)
    assert recorded == dict(score=median, samples=values, score_change_percent=change(reference, median))
for round_id in range(1, 6):
    pair = {r['variant']: r['scores']['Richards'] for r in richards if r['round'] == round_id}
    assert pair['after'] < pair['before']

gc = read('gc-observer-proof.json')['records']
assert len(gc) == 14 and all(r['gc_in_timed_region'] == 0 and r['n'] == 20000000 for r in gc)
assert assessment['observed_timed_GC_events'] == sum(r['gc_in_timed_region'] for r in gc)
addresses = read('layout-addresses.json')
assert addresses['layout-control'] == addresses['direct-entry']
paths = read('paths.json')
for variant, counts in [('before', [84, 22, 25]), ('after', [100, 31, 18])]:
    phases = paths[variant]
    assert [phases[k]['instructions'] for k in ['entry', 'return', 'result_cleanup']] == counts
    assert phases['total'] == sum(counts)
    for key in ['entry', 'return', 'result_cleanup']:
        assert phases[key]['instructions'] == len(phases[key]['path'])
print('Archived samples, medians, checksums, zero-GC observations, layout and path counts verified.')
