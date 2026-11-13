"""Archive the completed cohort; refuse partial, changed or invalid inputs."""
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import statistics
import tarfile

root = Path.cwd()
job = root / '.obj-mainline-accept-20261114'
status = json.loads((job / 'timing-status.json').read_text())
assert status.get('complete') is True
stage = status['stages'][-1]
assert stage['returncode'] == 0 and stage['valid_clock'] and not stage['running']
source = Path(stage['output'])
assert not (source / 'INVALID.json').exists()
metadata = json.loads((source / 'metadata.json').read_text())
runs = json.loads((source / 'runs.json').read_text())
summary = json.loads((source / 'summary.json').read_text())
proof = json.loads((job / 'proof.json').read_text())
names = list(proof['variants'])
assert len(runs) == 15 and len(names) == 5
assert metadata['rounds'] == 3 and metadata['suite'] is None
assert metadata['engine_commit'] == proof['commit']
assert len(metadata['bytecode_sha256']) == 21
digest = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
for name in names:
    assert [r['round'] for r in runs if r['variant'] == name] == [1, 2, 3]
    binary = metadata['binaries'][name]
    assert digest(binary['path']) == binary['sha256'] == proof['variants'][name]['sha256']
for relative, expected in metadata['source_sha256'].items():
    assert digest(root / relative) == expected, relative
bytecode = root.parent / 'quickjs-ic-bench/arm64-bytecode-20261108/bytecode'
for name, expected in metadata['bytecode_sha256'].items():
    assert digest(bytecode / name) == expected, name
assert all(r['valid'] and r['returncode'] == 0 and len(r['scores']) == 18 for r in runs)
for r in runs:
    log = (source / 'logs' / f"{r['round']}-{r['variant']}.log").read_text()
    backend = metadata['binaries'][r['variant']]['backend']
    assert f'backend={backend} bytecode_files_loaded=21 source_files_loaded=0' in log

destination = root / 'doc/asm/benchmarks/mainline-accept-20261114'
destination.mkdir()
for name in ('metadata.json', 'summary.json'):
    shutil.copy2(source / name, destination / name)
for name in ('proof.json', 'run.py', 'timing-status.json'):
    shutil.copy2(job / name, destination / name)
(destination / 'runs.json.gz').write_bytes(gzip.compress((source / 'runs.json').read_bytes(), mtime=0))
with tarfile.open(destination / 'logs.tar.gz', 'w:gz') as archive:
    for p in sorted((source / 'logs').glob('*.log')):
        archive.add(p, arcname=p.name)

pairs = [('current_plain', 'before_plain'), ('current_tos', 'before_tos'),
         ('current_tos', 'repaired_tos')]
results = {}
for suite, variants in summary.items():
    results[suite] = {}
    for after, before in pairs:
        changes = [100 * (a / b - 1) for a, b in zip(variants[after]['values'], variants[before]['values'])]
        results[suite][f'{after}/{before}'] = {
            'median_change_percent': 100 * (variants[after]['median'] / variants[before]['median'] - 1),
            'paired_changes_percent': changes,
            'paired_directions': ['positive' if n > 0 else 'negative' if n < 0 else 'equal' for n in changes],
            'cv_before_percent': variants[before]['cv_percent'],
            'cv_after_percent': variants[after]['cv_percent'],
        }
(destination / 'results.json').write_text(json.dumps(results, indent=2) + '\n')
rows = ['# Same-cohort complete non-PGO Octane results', '',
        '| Case | Plain before | Plain current | Change | Cached before | Cached repaired | Cached current | Current / before | Current / repaired |',
        '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
for suite, variants in summary.items():
    v = {n: variants[n]['median'] for n in names}
    change = lambda a, b: f'{100 * (v[a] / v[b] - 1):+.2f}%'
    rows.append(f"| {suite} | {v['before_plain']:g} | {v['current_plain']:g} | {change('current_plain', 'before_plain')} | "
                f"{v['before_tos']:g} | {v['repaired_tos']:g} | {v['current_tos']:g} | {change('current_tos', 'before_tos')} | {change('current_tos', 'repaired_tos')} |")
(destination / 'cases.md').write_text('\n'.join(rows) + '\n')
(destination / 'validation.json').write_text(json.dumps({
    'valid_processes': len(runs), 'expected_processes': 15,
    'all_rounds_variants_present': True, 'complete_suite_scores_per_process': 18,
    'offline_bytecodes': 21, 'source_loads': 0,
    'binary_hashes_match_proof': True, 'bytecode_hashes_match': True,
    'engine_source_hashes_match_at_archive': True,
    'clock_valid': True, 'individual_samples_excluded': 0,
    'historical_invalid_cohorts': [s for s in status['stages'] if not s.get('valid_clock', True)],
}, indent=2) + '\n')
shutil.copy2(job / 'archive.py', destination / 'archive.py')
print(json.dumps(summary['Score (version 9)'], indent=2))
