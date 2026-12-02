from pathlib import Path
import json,hashlib,shutil,gzip,difflib,subprocess
R=Path.cwd();T=R.parent/'quickjs-llvm-ic-transition';A=T/'.obj-cache-cause';O=R/'.obj-keyed-bridge';E=R/'doc/asm/inline-cache/evidence/cached-numeric-services';E.mkdir(parents=True,exist_ok=True)
def clean(v):
 if isinstance(v,dict):return {k:clean(x) for k,x in v.items() if k not in ['processes','cpu_processes']}
 if isinstance(v,list):return [clean(x) for x in v]
 return v
def copy(p,d):
 d.parent.mkdir(parents=True,exist_ok=True)
 if p.suffix=='.json':d.write_text(json.dumps(clean(json.loads(p.read_text())),indent=2)+'\n')
 elif p.suffix in ['.log','.txt','.patch','.inc']:
  with gzip.open(str(d)+'.gz','wb') as f:f.write(p.read_bytes())
 else:shutil.copy2(p,d)
def tree(root,dest):
 for p in sorted(root.rglob('*')):
  if not p.is_file():continue
  rel=p.relative_to(root)
  if any(x in ['source','gen'] or x.endswith('.dSYM') for x in rel.parts):continue
  if p.suffix not in ['.json','.py','.c','.s','.log','.txt','.inc','.patch','.conf']:continue
  copy(p,dest/rel)
# Executed scripts, diagnostics and all raw captured score/counter records.
for name in ['hardware.py','phase.py','phase-counters.c','bridges.py','key-types.py','array-types.py','build-controls.py','build-keyed.py','controls-phase.py']:
 copy(A/name,E/'analysis'/name)
for name in ['hardware','phase','bridges','key-types','array-types','read-bypass','store-bypass','keyed-bypass','index-skip','controls-phase','probes','assembly']:
 tree(A/name,E/'analysis'/name)
for name in ['hardware.log','phase.log','bridges.log','key-types.log','array-types.log','build-controls.log','build-keyed.log','controls-phase.log']:
 copy(A/name,E/'analysis'/name)
# Explicit control diffs avoid archiving redundant whole source checkouts.
M=R.parent/'quickjs-llvm-ic-metadata'
for label in ['read-bypass','store-bypass','keyed-bypass','index-skip']:
 S=A/label/'source';patch=[]
 for rel in ['quickjs-asm-properties-runtime.inc','tools/asmgen/feedback_ir.py','tools/asmgen/heap_ir.py','tools/asmgen/operations.py','tools/asmgen/backend.py']:
  a=M/rel;b=S/rel
  if b.exists() and a.read_bytes()!=b.read_bytes():patch.extend(difflib.unified_diff(a.read_text().splitlines(True),b.read_text().splitlines(True),fromfile='a/'+rel,tofile='b/'+rel))
 with gzip.open(E/'analysis'/label/'control.patch.gz','wb') as f:f.write(''.join(patch).encode())
# The complete prior full cohort includes its unmerged third image.
tree(T/'.obj-ic-noalloc/full-octane',E/'full-cohort')
for n in ['octane.py','measure-full.py','measure-environment.json','full-measure.log']:
 copy(T/'.obj-ic-noalloc'/n,E/'full-cohort'/n)
patch=subprocess.check_output(['git','-C',str(T),'diff','--','quickjs.c','quickjs-ic-runtime.inc','tests/test_ic_transitions.c'])
with gzip.open(E/'full-cohort/third-image-unmerged.patch.gz','wb') as f:f.write(patch)
# Keep the measured first split independently from the final context-sharing one.
tree(O/'v1',E/'fix-v1')
# Current measurement/correctness: exclude other nested snapshots to avoid duplicates.
for p in sorted(O.iterdir()):
 if p.name=='v1':continue
 if p.is_dir() and p.name in ['plain','tos','c','phase','targeted']:tree(p,E/'fix'/p.name)
 elif p.is_file() and p.suffix in ['.json','.py','.c','.s','.log']:copy(p,E/'fix'/p.name)
patch=subprocess.check_output(['git','diff','--','quickjs-asm-properties-runtime.inc'])
with gzip.open(E/'fix/implementation.patch.gz','wb') as f:f.write(patch)
prov=dict(original='68a1166',parent='af66ace',scope='Cached IC cause analysis and isolated shared C-service frame fix; goal remains active',unmerged_full_cohort_third_image='spare-capacity transition experiment; not part of this fix',privacy='Unrelated process inventories omitted; all score/counter samples retained',native_time_labels='Initial phase logs user_ns/system_ns are raw API values, not ns; only instructions/cycles used; subsequent captures use raw labels',files={str(p.relative_to(E)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(E.rglob('*')) if p.is_file()})
(E/'provenance.json').write_text(json.dumps(prov,indent=2)+'\n');print('ARCHIVED',len(prov['files']),'files',sum(p.stat().st_size for p in E.rglob('*') if p.is_file()),'bytes')
