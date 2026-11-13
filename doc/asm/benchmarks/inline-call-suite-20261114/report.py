import gzip,hashlib,json,math,shutil,statistics,tarfile
from pathlib import Path
root=Path.cwd();raw=root/'.obj-inline-suite-20261114';dest=root/'doc/asm/benchmarks/inline-call-suite-20261114';status=json.loads((raw/'timing-status.json').read_text());assert status.get('complete')
selected={p:Path(next(s['output'] for s in reversed(status['stages']) if s['phase']==p and s['valid_clock'] and s['returncode']==0)) for p in ['octane','jetstream']}
for name in ['build-proof.json','correctness.json','interpreter-isolated-results.json','timing-status.json','prepare.py','isolate.py','run.py','report.py','interpreter-isolated.js','initial-local-timezone-correctness.json']:
 shutil.copy2(raw/name,dest/name)
for name in ['original-C-interpreter.log','initial-local-timezone-intl.log','prepare-complete.log','isolate.log']:(dest/(name+'.gz')).write_bytes(gzip.compress((raw/name).read_bytes(),mtime=0))
with tarfile.open(dest/'correctness-logs.tar.gz','w:gz') as archive:archive.add(raw/'logs',arcname='logs')
for phase,p in selected.items():
 d=dest/phase;d.mkdir(exist_ok=True)
 for f in p.glob('*.json'):
  if f.name=='runs.json':(d/'runs.json.gz').write_bytes(gzip.compress(f.read_bytes(),mtime=0))
  else:shutil.copy2(f,d/f.name)
 with tarfile.open(d/'logs.tar.gz','w:gz') as archive:archive.add(p/'logs',arcname='logs')
 for f in ('metadata.json','summary.json'):assert (d/f).exists()
# Retain invalid attempts in full, with explicit exclusion markers, if any.
for s in status['stages']:
 if not s['valid_clock']:
  p=Path(s['output']);d=dest/'invalid-cohorts'/p.name;d.mkdir(parents=True,exist_ok=True)
  for f in p.glob('*.json'):(d/(f.name+'.gz')).write_bytes(gzip.compress(f.read_bytes(),mtime=0))
  with tarfile.open(d/'logs.tar.gz','w:gz') as archive:archive.add(p/'logs',arcname='logs')
oc=json.loads((selected['octane']/'summary.json').read_text());oc_runs=json.loads((selected['octane']/'runs.json').read_text());assert len(oc_runs)==12 and all(x['valid'] for x in oc_runs)
js=json.loads((selected['jetstream']/'summary.json').read_text());js_runs=json.loads((selected['jetstream']/'runs.json').read_text());assert len(js['common_workloads'])==54 and len(js_runs)==648 and all(x['valid'] for x in js_runs)
text='\n## Complete results\n\nAll 12 Octane runs and 648 JetStream workload processes are valid. '
text+='Both accepted timing cohorts pass the wall/monotonic clock monitor. '
text+='All workload validations and final source/binary hash gates pass.\n\n'
text+='| Suite | Mode | Default | Inline | Change |\n| --- | --- | ---: | ---: | ---: |\n'
final={}
for suite in ['Octane','JetStream JS subset']:
 final[suite]={}
 for mode in ['plain','tos']:
  b='default_'+mode;a='inline_'+mode
  before=oc['Score (version 9)'][b]['median'] if suite=='Octane' else js['geomean_of_case_medians'][b]
  after=oc['Score (version 9)'][a]['median'] if suite=='Octane' else js['geomean_of_case_medians'][a]
  delta=100*(after/before-1);final[suite][mode]={'default':before,'inline':after,'change_percent':delta}
  text+=f'| {suite} | {mode} | {before:.6f} | {after:.6f} | {delta:+.2f}% |\n'
text+='\nOctane complete totals and paired rounds (score higher is better):\n\n'
text+='| Mode | Default rounds | Inline rounds | Paired changes | CV default / inline |\n| --- | --- | --- | --- | --- |\n'
for mode in ['plain','tos']:
 b='default_'+mode;a='inline_'+mode;bv=oc['Score (version 9)'][b]['values'];av=oc['Score (version 9)'][a]['values'];delta=[100*(a/b-1) for a,b in zip(av,bv)]
 text+=f"| {mode} | {' / '.join(str(int(x)) for x in bv)} | {' / '.join(str(int(x)) for x in av)} | {' / '.join(f'{x:+.2f}%' for x in delta)} | {oc['Score (version 9)'][b]['cv_percent']:.2f}% / {oc['Score (version 9)'][a]['cv_percent']:.2f}% |\n"
text+='\nJetStream paired synthetic-round geometric-mean changes (each round uses\nthe same 54 workloads; the primary aggregate above uses case medians):\n\n'
for mode in ['plain','tos']:
 b=js['per_round_geomeans']['default_'+mode];a=js['per_round_geomeans']['inline_'+mode];delta=[100*(x/y-1) for x,y in zip(a,b)];text+=f"- {mode}: "+' / '.join(f'{x:+.2f}%' for x in delta)+'.\n'
text+='\nPer-case medians and CV are in [JetStream cases](jetstream/cases.md) and\n[Octane cases](octane/cases.md). All successful samples are retained; no\nscore-based trimming or exclusions are applied. Source/binary hashes are\nin each metadata file and build-proof.json. The raw run payloads and stdout\nare compressed without content changes.\n'
(dest/'README.md').write_text((dest/'README.md').read_text().replace('Timing results follow when complete.','The complete results are below.')+text)
for phase,summary in [('octane',oc),('jetstream',js['cases'])]:
 rows=['# Same-cohort per-case results','', '| Case | Plain default | Plain inline | Change | CV default / inline | Cached default | Cached inline | Change | CV default / inline |','| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | --- |']
 for case,entry in summary.items():
  if case=='Score (version 9)':continue
  e=entry if phase=='octane' else entry['variants'];cols=[case]
  for mode in ['plain','tos']:
   b=e['default_'+mode];a=e['inline_'+mode];cols += [f"{b['median']:.6f}",f"{a['median']:.6f}",f"{100*(a['median']/b['median']-1):+.2f}%",f"{b['cv_percent']:.2f}% / {a['cv_percent']:.2f}%"]
  rows.append('| '+' | '.join(cols)+' |')
 (dest/phase/'cases.md').write_text('\n'.join(rows)+'\n')
(dest/'results.json').write_text(json.dumps(final,indent=2)+'\n');print(json.dumps(final,indent=2))
