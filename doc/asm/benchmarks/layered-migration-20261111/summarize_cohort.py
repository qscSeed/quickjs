#!/usr/bin/env python3
"""Summarize a completed two-round full cohort, retaining per-suite review flags.

Review flags identify repeat losses; they are not automatic acceptance rules.
Input scores come unchanged from tools/bench-asm-codegen.py.
"""
import argparse
import json
from pathlib import Path

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('cohort',type=Path)
a=p.parse_args();root=a.cohort
meta=json.loads((root/'metadata.json').read_text())
runs=json.loads((root/'runs.json').read_text())
scores=json.loads((root/'summary.json').read_text())
assert meta.get('finished') and meta['rounds']==2 and not meta['suite']
labels=('base96','parent189','layer193','layer201','layer203','layer210','layer215')
assert len(runs)==28 and all(r['valid'] and r['returncode']==0 for r in runs)
assert set(scores['Score (version 9)'])=={n+s for n in labels for s in ('','_tos')}
def delta(a,b):return (a/b-1)*100
rows=[];flags=[]
for suffix,mode in (('','plain'),('_tos','cached')):
    for index,label in enumerate(labels):
        name=label+suffix;parent=(labels[index-1] if index else label)+suffix
        row=scores['Score (version 9)'][name]
        rows.append({'mode':mode,'variant':label,'values':row['values'],'median':row['median'],
                     'vs_parent_percent':delta(row['median'],scores['Score (version 9)'][parent]['median']),
                     'vs_96_percent':delta(row['median'],scores['Score (version 9)']['base96'+suffix]['median']),
                     'vs_189_percent':delta(row['median'],scores['Score (version 9)']['parent189'+suffix]['median'])})
        if index<2:continue
        for suite,variants in scores.items():
            if suite=='Score (version 9)':continue
            candidate=variants[name];previous=variants[parent]
            paired=[delta(x,y) for x,y in zip(candidate['values'],previous['values'])]
            if all(x<-2 for x in paired):
                flags.append({'mode':mode,'variant':label,'parent':parent,'suite':suite,
                              'round_deltas_percent':paired,'median_delta_percent':delta(candidate['median'],previous['median'])})
report={'kind':'standard full-run Octane; unchanged 21-file bytecode corpus','scores':rows,'review_flags':flags}
(root/'comparison.json').write_text(json.dumps(report,indent=2)+'\n')
lines=['# Full non-PGO cohort','',
       'O3 handlers, C O2, unchanged C source/objects, no PGO/LTO/static branch weights.',
       'Two alternate-order rounds. Values are standard full-run Octane scores.',
       'Each candidate is compared with its adjacent migration parent and original96.','',
       '| Mode | Layer | Round scores | Median | vs parent | vs96 | vs189 |',
       '|---|---|---|---:|---:|---:|---:|']
for row in rows:
    lines.append('| {mode} | {variant} | {values} | {median:g} | {vs_parent_percent:+.2f}% | {vs_96_percent:+.2f}% | {vs_189_percent:+.2f}% |'.format(**row))
lines+=['','## Per-suite repeated-loss review','',
        'These flags mean both within-round candidate/parent changes are below -2%.',
        'They require review with the retained isolated-suite experiments and baseline drift.','',
        '| Mode | Layer | Suite | Round deltas | Median delta |','|---|---|---|---|---:|']
for flag in flags:
    lines.append('| {mode} | {variant} | {suite} | {round_deltas_percent} | {median_delta_percent:+.2f}% |'.format(**flag))
if not flags:lines.append('| — | — | No repeated losses exceeding 2% | — | — |')
(root/'comparison.md').write_text('\n'.join(lines)+'\n')
print(json.dumps(report,indent=2))
