from pathlib import Path
import json,subprocess,statistics
R=Path.cwd();D=R/'.obj-cell-diag';V=R.parent/'quickjs-llvm-ic-validity/.obj-cell-diag'
for name in ['collect.py','analyze.py']:subprocess.run(['python3',str(D/name)],check=True)
parent=json.loads((V/'summary.json').read_text());current=json.loads((D/'summary.json').read_text());results={}
for suite in parent['summary']:
    a=parent['summary'][suite]['samples'];b=current['summary'][suite]['samples'];metrics={}
    for field in ['allocated','bytes','freed','eviction_frees','live','live_bytes']:
        before=[x[field] for x in a];after=[x[field] for x in b]
        metrics[field]=dict(parent=before,current=after,change_percent=100*(statistics.geometric_mean(y/x for x,y in zip(before,after))-1) if all(before) and all(after) else None)
    results[suite]=metrics
(R/'.obj-capacity/diagnostic-comparison.json').write_text(json.dumps(dict(scope='UNSCORED lifecycle event counts, unchanged fixed workload/checks; not timings, scores or per-handler latency',parent_reference='41e2552 runtime 5ac716c',candidate_contract=13,comparison=results),indent=2)+'\n')
print('CAPACITY EVENT COMPARISON COMPLETE',flush=True)
