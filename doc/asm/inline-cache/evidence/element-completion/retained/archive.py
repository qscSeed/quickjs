from pathlib import Path
import gzip,hashlib,json,shutil
R=Path.cwd();D=R/'doc/asm/inline-cache/evidence/element-completion';D.mkdir(parents=True,exist_ok=True);manifest=[]
sha=lambda b:hashlib.sha256(b).hexdigest()
for label,root in [('shared',R/'.obj-elements'),('outlined',R/'.obj-elements-outline'),('retained',R/'.obj-elements-retained')]:
 for p in sorted(root.rglob('*')):
  if not p.is_file() or any(part.endswith('.dSYM') or part in ('__pycache__','markers') for part in p.parts):continue
  if p.name in ('source-map.json','archive.log','publish.log','publish.py') or p.suffix not in ('.py','.c','.log','.json','.s','.patch','.txt','.conf'):continue
  rel=Path(label)/p.relative_to(root);q=D/rel;q.parent.mkdir(parents=True,exist_ok=True);raw=p.read_bytes()
  if p.suffix in ('.s','.patch') or len(raw)>128*1024 and p.suffix=='.json':
   plain=q;q=Path(str(q)+'.gz');q.write_bytes(gzip.compress(raw,mtime=0));assert gzip.decompress(q.read_bytes())==raw
   if plain.exists():assert plain.read_bytes()==raw;plain.unlink()
  else:q.write_bytes(raw)
  manifest.append(dict(path=str(q.relative_to(D)),original_path=str(rel),bytes=q.stat().st_size,sha256=sha(q.read_bytes()),original_bytes=len(raw),original_sha256=sha(raw)))
upstream=R.parent/'quickjs-llvm-builtins/.obj-validation-20261201/upstream/errors.txt';(D/'upstream-errors.txt').write_bytes(upstream.read_bytes())
(D/'provenance.json').write_text(json.dumps(dict(accepted_commit='5ac716cc2aa7367e46e75aa86f313f3261533d87',pre_sparse_commit='d4e4fe63f309845c6eb892398402d91e15cc03be',decision='Both candidates rejected; production instructions restored identically; retain alternating receiver representation tests and diagnostics only',bytecode_version=7,native_abi=11,coordination_file='/Users/wangyimin/workspace/meituan/PERF_STATUS.json',files=manifest),indent=2)+'\n')
for r in manifest:
 p=D/r['path'];raw=p.read_bytes();assert sha(raw)==r['sha256'];decoded=gzip.decompress(raw) if p.suffix=='.gz' else raw;assert sha(decoded)==r['original_sha256']
print('ARCHIVED AND VERIFIED',len(manifest),'artifacts,',sum(x['bytes'] for x in manifest),'bytes',flush=True)
