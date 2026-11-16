"""Archive only a complete, hash-verified paired PGO cohort."""
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import statistics
import tarfile

root=Path.cwd();work=root/'.obj-octane-whole-pgo-20261116/retry'
status=json.loads((work/'timing-status.json').read_text());assert status['complete']
stage=status['stages'][-1];assert stage['valid_clock'] and not stage['running'] and stage['returncode']==0
bench=Path(stage['output']);assert not (bench/'INVALID.json').exists()
metadata=json.loads((bench/'metadata.json').read_text())
runs=json.loads((bench/'runs.json').read_text());summary=json.loads((bench/'summary.json').read_text())
assert len(runs)==16 and all(r['valid'] and r['returncode']==0 and len(r['scores'])==18 for r in runs)
assert metadata['rounds']==4 and metadata['suite'] is None
digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
source_proof=json.loads((work/'source-proof.json').read_text())
for name,expected in source_proof['source_sha256'].items():
    assert digest(root/name)==expected,name
    assert digest(Path(source_proof['source_snapshot'])/name)==expected,name
for name,expected in metadata['source_sha256'].items():assert digest(root/name)==expected,name
bytecode=root.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode'
for name,expected in metadata['bytecode_sha256'].items():assert digest(bytecode/name)==expected,name
for name,binary in metadata['binaries'].items():
    assert digest(binary['path'])==binary['sha256']
    assert [r['round'] for r in runs if r['variant']==name]==[1,2,3,4]
assert all(r['returncode']==0 for r in json.loads((work/'commands.json').read_text()))

out=root/'doc/asm/benchmarks/whole-program-pgo-20261116';out.mkdir()
for name in ('prepare.py','measure.py','inspect.py','archive.py','source-proof.json','profile-use-proof.json',
             'commands.json','timed-binaries.json','timing-status.json','prepare-complete.json'):
    shutil.copy2(work/name,out/name)
for name in ('metadata.json','summary.json'):shutil.copy2(bench/name,out/name)
(out/'runs.json.gz').write_bytes(gzip.compress((bench/'runs.json').read_bytes(),mtime=0))
with tarfile.open(out/'benchmark-logs.tar.gz','w:gz') as archive:
    for log in sorted((bench/'logs').glob('*.log')):archive.add(log,arcname=log.name)
with tarfile.open(out/'preparation-logs.tar.gz','w:gz') as archive:
    for log in sorted((work/'logs').glob('*.log')):archive.add(log,arcname=log.name)
for mode in ('plain','tos'):
    d=out/mode;d.mkdir()
    proof=json.loads((work/mode/'proof.json').read_text())
    assert digest(work/mode/'merged.profdata')==proof['profile_sha256']
    assert digest(work/mode/'octane.profdata')==proof['octane_profile_sha256']
    for name,expected in proof['aux_raw_sha256'].items():assert digest(work/mode/'aux'/name)==expected
    for name in ('proof.json','off-objects.json','train-objects.json','use-objects.json',
                 'off-build-config.txt','train-build-config.txt','use-build-config.txt','octane.profdata.json'):
        shutil.copy2(work/mode/name,d/name)
    for phase in ('off','train','use'):
        (d/(phase+'-manifest.json.gz')).write_bytes(gzip.compress((work/mode/phase/'generated/manifest.json').read_bytes(),mtime=0))

results={};rows=['# Whole-program PGO: complete Octane component medians','',
    '| Component | Plain off | Plain PGO | Change | Cached off | Cached PGO | Change |',
    '| --- | ---: | ---: | ---: | ---: | ---: | ---: |']
for suite,variants in summary.items():
    results[suite]={}
    for mode in ('plain','tos'):
        before,after=variants[mode+'_off'],variants[mode+'_pgo']
        results[suite][mode]={'off_median':before['median'],'pgo_median':after['median'],
            'median_change_percent':100*(after['median']/before['median']-1),
            'paired_changes_percent':[100*(a/b-1) for a,b in zip(after['values'],before['values'])],
            'off_cv_percent':before['cv_percent'],'pgo_cv_percent':after['cv_percent']}
    a,b=results[suite]['plain'],results[suite]['tos']
    rows.append(f"| {suite} | {a['off_median']:g} | {a['pgo_median']:g} | {a['median_change_percent']:+.2f}% | {b['off_median']:g} | {b['pgo_median']:g} | {b['median_change_percent']:+.2f}% |")
(out/'results.json').write_text(json.dumps(results,indent=2)+'\n')
(out/'cases.md').write_text('\n'.join(rows)+'\n')
(out/'validation.json').write_text(json.dumps({'valid_runs':16,'expected_runs':16,'complete_suite_scores':18,
    'offline_bytecodes':21,'workload_source_file_loads':0,'dynamic_eval_still_allowed':True,
    'source_snapshot_matches_current_commit':True,'binary_bytecode_hash_gates':True,'clock_valid':True,
    'bootstrap_or_failed_attempt_profiles_included':False,'individual_valid_samples_excluded':0,
    'excluded_clock_cohorts':[s for s in status['stages'] if not s.get('valid_clock',True)]},indent=2)+'\n')
print(json.dumps(results['Score (version 9)'],indent=2))
