#!/usr/bin/env python3
"""Freeze small remaining candidates without advancing the accepted Git baseline.

All smoke/compiler work finishes before serial timing. Each candidate retains
its exact source snapshot, so acceptance can restore and commit one layer at a
time after comparing adjacent frozen variants. No commits are made here.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('output',type=Path)
p.add_argument('--artifact-root',type=Path,required=True)
p.add_argument('--resume',type=int,help='resume at the next not-yet-prepared layer')
p.add_argument('--resume-current',action='store_true',help='current source/docs already at the resumed layer')
a=p.parse_args();out=a.output.resolve();out.mkdir(parents=True,exist_ok=a.resume is not None)
root=Path.cwd();index=json.loads((out/'index.json').read_text()) if a.resume else []
def run(cmd,log=None):
 result=subprocess.run(list(map(str,cmd)),capture_output=True,text=True)
 text=result.stdout+result.stderr
 if log:Path(log).write_text(text)
 if result.returncode:raise RuntimeError(' '.join(map(str,cmd))+'\n'+text)
 return text
def snapshot(path,count):
    path.mkdir(parents=True,exist_ok=True)
    files={f for f in root.glob('quickjs-asm*') if f.is_file()}
    files.update(root.glob('tools/asmgen/*.py'));files.add(root/'tools/asmgen/contract.json')
    files.update(f for f in (root/'tests').glob('test_asm*') if f.suffix in ('.c','.js'))
    files.update(root/f for f in ('Makefile','tools/octane-bytecode.c','doc/asm/ALL_HANDLER_MIGRATION.md','doc/asm/HANDLER_COMPILER.md'))
    hashes={}
    for file in sorted(files):
     name=file.relative_to(root);dest=path/'source'/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(file,dest)
     hashes[str(name)]=hashlib.sha256(file.read_bytes()).hexdigest()
    (path/'snapshot.json').write_text(json.dumps({'count':count,'accepted_head':run(['git','rev-parse','HEAD']).strip(),'source_sha256':hashes},indent=2)+'\n')
if not a.resume:snapshot(out/'parent189',189)
for count,parent,commit in ((193,'f5474be','783612b'),(201,'783612b','0525894'),(203,'0525894','0a56828'),(210,'0a56828','fa0cf31'),(215,'fa0cf31','29ca2b4')):
 if a.resume and count<a.resume:continue
 print('PREPARE',count,flush=True)
 prepared=root/f'.obj-layered/prepare{count}'
 for directory in ('tools','tests'):
  for file in (prepared/directory).rglob('*'):
   if file.is_file():shutil.copy2(file,root/file.relative_to(prepared))
 for file in prepared.glob('quickjs-*'):
  target=root/file.name
  shutil.copy2(file,target)
  if file.name.endswith('.S.inc'):
   text=target.read_text().rstrip();target.write_text(text+'\n' if text else '')
 patch=subprocess.check_output(['git','diff',parent,commit,'--','doc/asm/ALL_HANDLER_MIGRATION.md','doc/asm/HANDLER_COMPILER.md'])
 if not (a.resume_current and count==a.resume):subprocess.run(['git','apply','-'],input=patch,check=True)
 path=out/str(count);path.mkdir(exist_ok=a.resume_current and count==a.resume)
 run([sys.executable,'-m','unittest','discover','-s','tools/asmgen'],path/'compiler.log')
 run([sys.executable,'doc/asm/benchmarks/layered-migration-20261111/build.py',path/'build','--artifact-root',a.artifact_root.resolve()],path/'smoke.log')
 proof=json.loads((path/'build/proof.json').read_text())
 assert all(m['handlers']==count for m in proof['modes'].values())
 snapshot(path,count)
 index.append({'count':count,'path':str(path),'plain':str(path/'build/plain/runner'),'tos':str(path/'build/tos/runner')})
 (out/'index.json').write_text(json.dumps(index,indent=2)+'\n')
 print('FROZEN',count,len(json.loads((path/'snapshot.json').read_text())['source_sha256']),'sources; smoke and compiler checks pass',flush=True)
print('All candidates frozen. Git baseline unchanged. Run timing separately.',flush=True)
