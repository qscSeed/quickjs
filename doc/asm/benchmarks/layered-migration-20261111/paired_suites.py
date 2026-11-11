#!/usr/bin/env python3
"""Diagnose drift by pairing frozen variants within each unchanged Octane suite.

Suite isolation changes cross-suite heap history. The geometric summary below
is diagnostic, not a claimed full-run Octane score. All registered suites and
latency results are retained; each process loads the same 21 bytecode files.
"""
import argparse
import json
import math
from pathlib import Path
import statistics
import subprocess
import sys

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('output',type=Path)
p.add_argument('--bytecode-dir',required=True,type=Path)
p.add_argument('--plain',action='append',default=[])
p.add_argument('--cached',action='append',default=[])
p.add_argument('--rounds',type=int,default=2)
a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
suites=('Richards','DeltaBlue','Crypto','RayTrace','EarleyBoyer','RegExp','Splay','NavierStokes','PdfJS','Mandreel','Gameboy','CodeLoad','Box2D','zlib','Typescript')
all_scores={};summary={}
for suite in suites:
    command=[sys.executable,'tools/bench-asm-codegen.py',str(a.output/suite),'--bytecode-dir',str(a.bytecode_dir),'--rounds',str(a.rounds),'--order','alternate','--suite',suite]
    for key in ('plain','cached'):
        for variant in getattr(a,key):command+=['--'+key,variant]
    print('SUITE',suite,flush=True);subprocess.run(command,check=True)
    results=json.loads((a.output/suite/'summary.json').read_text())
    results.pop('Score (version 9)')
    summary.update(results)
    for name,variants in results.items():
        for variant,row in variants.items():all_scores.setdefault(variant,[]).append(row['median'])
    aggregate={name:math.exp(statistics.mean(map(math.log,values))) for name,values in all_scores.items()}
    (a.output/'summary.json').write_text(json.dumps({'kind':'isolated-suite diagnostic, not full-run Octane score','suites':summary,'geometric_mean_of_medians':aggregate},indent=2)+'\n')
print('DIAGNOSTIC',json.dumps(aggregate),flush=True)
