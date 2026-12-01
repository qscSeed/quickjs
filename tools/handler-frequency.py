#!/usr/bin/env python3
"""Rank measured opcode executions, keeping frequency distinct from CPU time."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'tools/asmgen'))
from operations import operations


def census(paths,migrated=None):
    names=re.findall(r'^(?:DEF|IC)\(\s*(\w+),',(ROOT/'quickjs-opcode.h').read_text(),re.M)
    families={name:p.stem.removeprefix('quickjs-asm-') for p in ROOT.glob('quickjs-asm-*.h')
              for name in re.findall(r'^ASM_NATIVE\((\w+),',p.read_text(),re.M)}
    counts=collections.Counter()
    for path in paths:
        for number,line in enumerate(path.read_text().splitlines(),1):
            backend,index,name,value=line.split();index,value=int(index),int(value)
            if backend!='aarch64' or not 0<=index<len(names) or names[index]!=name or value<=0:
                raise ValueError(f'{path}:{number}: invalid native opcode count')
            counts[name]+=value
    total=sum(counts.values())
    if not total:raise ValueError('empty execution census')
    migrated=set(migrated) if migrated is not None else {s.name for s in operations()}
    rows=[{'rank':i,'opcode':n,'executions':v,'percent':100*v/total,
           'generated':n in migrated,'family':families[n]} for i,(n,v) in enumerate(counts.most_common(),1)]
    remaining=[dict(row,remaining_rank=i) for i,row in enumerate((r for r in rows if not r['generated']),1)]
    return {'total_executions':total,'observed_opcodes':len(counts),
            'generated_opcodes':sorted(migrated),'generated_execution_percent':100*sum(counts[n] for n in migrated)/total,
            'inputs':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
            'rows':rows,'remaining':remaining,
            'limits':'Execution counts, not CPU-time shares. Trace mode disables TOS caching and adds counters; adaptive benchmark iteration counts differ from uninstrumented runs.'}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('traces',type=Path,nargs='+')
    p.add_argument('--baseline-manifest',type=Path);p.add_argument('--json',action='store_true')
    p.add_argument('--limit',type=int,default=30);a=p.parse_args()
    migrated=None
    if a.baseline_manifest:migrated=[f['opcode'] for f in json.loads(a.baseline_manifest.read_text())['functions']]
    report=census(a.traces,migrated)
    if a.json:print(json.dumps(report,indent=2))
    else:
        print(f"executions={report['total_executions']} observed={report['observed_opcodes']} generated_share={report['generated_execution_percent']:.2f}%")
        for row in report['remaining'][:a.limit]:print(f"{row['remaining_rank']:3d} {row['opcode']:24s} {row['executions']:15d} {row['percent']:7.3f}%")
        print(report['limits'])


if __name__=='__main__':main()
