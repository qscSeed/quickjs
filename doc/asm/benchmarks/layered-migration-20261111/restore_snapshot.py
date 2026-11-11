#!/usr/bin/env python3
"""Restore one frozen layer after its performance gate, without changing HEAD.

Only files known to the cohort are touched; unexpected edits and C-source drift
stop restoration. The accepted-baseline ledger and benchmark evidence stay put.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('cohort',type=Path)
p.add_argument('count',type=int)
p.add_argument('--check-only',action='store_true')
a=p.parse_args();root=Path.cwd();cohort=a.cohort.resolve()
paths=[p for p in cohort.iterdir() if (p/'snapshot.json').is_file()]
selected=cohort/('parent189' if a.count==189 else str(a.count))
assert selected in paths,'unknown or incomplete source snapshot'
target=json.loads((selected/'snapshot.json').read_text())['source_sha256']
known={}
for path in paths:
 for name,sha in json.loads((path/'snapshot.json').read_text())['source_sha256'].items():known.setdefault(name,set()).add(sha)
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
for name,hashes in known.items():
 path=root/name
 if path.exists() and digest(path) not in hashes:raise RuntimeError('unexpected source edit; left untouched: '+name)
for name,sha in target.items():
 if digest(selected/'source'/name)!=sha:raise RuntimeError('corrupt frozen source: '+name)
proof_path=(selected/'build/proof.json') if a.count!=189 else root/'.obj-layered/189/proof.json'
# Source-only descendants can be restored before their native build. This
# witness gates unchanged C only; it is never treated as a candidate test proof.
if not proof_path.exists():proof_path=selected/'C-source-witness.json'
proof=json.loads(proof_path.read_text())
for name,sha in proof['C_source_sha256'].items():
 if digest(root/name)!=sha:raise RuntimeError('C/ABI source drift; left untouched: '+name)
if not a.check_only:
 for name in known.keys()-target.keys():
  path=root/name
  if path.exists():path.unlink()
 for name in target:
  dest=root/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(selected/'source'/name,dest)
 for name,sha in target.items():assert digest(root/name)==sha
print(('Verified' if a.check_only else 'Restored'),a.count,len(target),'exact source files; HEAD unchanged')
