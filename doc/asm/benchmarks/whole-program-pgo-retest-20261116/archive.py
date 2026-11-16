"""Publish an independent retest without modifying the previous cohort."""
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import tarfile

root=Path.cwd();work=root/'.obj-octane-whole-pgo-20261116/retest'
state=json.loads((work/'timing-status.json').read_text());assert state['complete']
stage=state['stages'][-1];assert stage['valid_clock'] and not stage['running'] and stage['returncode']==0
bench=Path(stage['output']);assert not (bench/'INVALID.json').exists()
metadata=json.loads((bench/'metadata.json').read_text())
runs=json.loads((bench/'runs.json').read_text());summary=json.loads((bench/'summary.json').read_text())
old=root/'doc/asm/benchmarks/whole-program-pgo-20261116'
previous=json.loads((old/'summary.json').read_text());old_metadata=json.loads((old/'metadata.json').read_text())
proof=json.loads((work/'proof.json').read_text());frozen=json.loads((work/'timed-binaries.json').read_text())
digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert len(runs)==16 and all(r['valid'] and r['returncode']==0 and len(r['scores'])==18 for r in runs)
assert metadata['rounds']==4 and metadata['order']=='alternate' and metadata['suite'] is None
assert metadata['bytecode_sha256']==old_metadata['bytecode_sha256']
for name,v in frozen.items():
    assert digest(v['path'])==v['sha256']==metadata['binaries'][name]['sha256']==old_metadata['binaries'][name]['sha256']
    assert v['path']==metadata['binaries'][name]['path']==old_metadata['binaries'][name]['path']
    assert [r['round'] for r in runs if r['variant']==name]==[1,2,3,4]
for name,expected in proof['unchanged_source_sha256'].items():assert digest(root/name)==expected,name
bytecode=root.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode'
for name,expected in metadata['bytecode_sha256'].items():assert digest(bytecode/name)==expected,name

out=root/'doc/asm/benchmarks/whole-program-pgo-retest-20261116';out.mkdir()
for name in ('metadata.json','summary.json'):shutil.copy2(bench/name,out/name)
for name in ('proof.json','timed-binaries.json','measure.py','timing-status.json','archive.py'):shutil.copy2(work/name,out/name)
(out/'runs.json.gz').write_bytes(gzip.compress((bench/'runs.json').read_bytes(),mtime=0))
with tarfile.open(out/'logs.tar.gz','w:gz') as archive:
    for p in sorted((bench/'logs').glob('*.log')):archive.add(p,arcname=p.name)
results={};rows=['# Independent PGO retest: component medians','',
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
totals=summary['Score (version 9)'];past=previous['Score (version 9)']
comparison={name:{'previous_median':past[name]['median'],'retest_median':v['median'],
    'cross_cohort_change_percent':100*(v['median']/past[name]['median']-1)} for name,v in totals.items()}
(out/'previous-comparison.json').write_text(json.dumps(comparison,indent=2)+'\n')
(out/'validation.json').write_text(json.dumps({'valid_runs':16,'expected_runs':16,'complete_suite_scores':18,
    'source_files_match_previous_implementation':True,'binary_bytes_and_paths_match_previous_cohort':True,
    'bytecodes_match_previous_cohort':True,'recompiled_or_retrained':False,'clock_valid':True,
    'individual_valid_samples_excluded':0,'invalid_clock_cohorts':[s for s in state['stages'] if not s.get('valid_clock',True)]},indent=2)+'\n')
print(json.dumps({'totals':results['Score (version 9)'],'previous_comparison':comparison},indent=2))
