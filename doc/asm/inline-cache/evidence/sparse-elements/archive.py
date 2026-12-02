from pathlib import Path
import shutil,json,hashlib,subprocess,gzip
R=Path.cwd();O=R/'.obj-sparse';D=R/'doc/asm/inline-cache/evidence/sparse-elements';D.mkdir(parents=True,exist_ok=True)
files=[]
for n in ['build.py','build.log','build.json','verify.py','sparse-tests.log','compiler.log','validate.py','test262.log','test262-results.json','asan.py','asan.log','asan-results.json','counts.py','bridge-counts.c','counts.log','counts.json','prepare-measure.py','prepare-measure.log','phase.py','octane.py','measure-all.py','measure-all.log','measure-environment.json','measure-targeted.py','targeted.log','proof-final.py','proof-final.json','archive.py']:
 p=O/n;assert p.is_file(),p;files.append(p)
for mode in ['plain','tos']:
 for n in ['test262.conf','test262.log','errors.txt','gen/manifest.json','gen-final/manifest.json','generate-final.log']:
  p=O/mode/n;assert p.is_file(),p;files.append(p)
 files+=list((O/mode).glob('counts-*.log'))
files+=[p for p in (O/'phase').rglob('*') if p.is_file() and p.suffix in ['.log','.json']]
files+=[p for p in (O/'targeted').rglob('*') if p.is_file() and p.suffix in ['.log','.json']]
files+=[p for p in (O/'full-octane').rglob('*') if p.is_file() and p.suffix in ['.log','.json']]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
manifest=[]
for p in sorted(set(files)):
 rel=p.relative_to(O);q=D/rel;q.parent.mkdir(parents=True,exist_ok=True);raw=p.read_bytes()
 if p.suffix=='.json' and len(raw)>256*1024:
  plain=q;q=Path(str(q)+'.gz');q.write_bytes(gzip.compress(raw,mtime=0));assert gzip.decompress(q.read_bytes())==raw
  if plain.exists():assert plain.read_bytes()==raw;plain.unlink()
 else:shutil.copy2(p,q);assert sha(q)==sha(p)
 manifest.append(dict(path=str(q.relative_to(D)),original_path=str(rel),bytes=q.stat().st_size,sha256=sha(q),original_bytes=len(raw),original_sha256=sha(p)))
# Production link inputs reuse the exact parent C/assembly members.
K=R.parent/'quickjs-llvm-ic-keyed-bridge/.obj-keyed-bridge';members={}
for mode in ['plain','tos']:
 a=K/mode/'libquickjs.a';b=O/mode/'libquickjs.a';names=subprocess.check_output(['ar','-t',str(a)],text=True).splitlines();assert names==subprocess.check_output(['ar','-t',str(b)],text=True).splitlines()
 rows=[]
 for name in names:
  x=subprocess.check_output(['ar','-p',str(a),name]);y=subprocess.check_output(['ar','-p',str(b),name]);same=x==y;assert same or name=='handlers.o' or name.startswith('__.SYMDEF');rows.append(dict(member=name,byte_identical=same,parent_sha256=hashlib.sha256(x).hexdigest(),current_sha256=hashlib.sha256(y).hexdigest()))
 members[mode]=rows
(D/'archive-members.json').write_text(json.dumps(members,indent=2)+'\n')
(D/'provenance.json').write_text(json.dumps(dict(parent_commit='d4e4fe63f309845c6eb892398402d91e15cc03be',original_commit='68a1166',candidate_source='perf/ic-sparse-elements',scope='checked sparse numeric own-data reads and existing writes; no PGO/LTO; full original Octane3 rotating rounds, frozen baseline/parent/current and both ABIs; separate diagnostic events and uninstrumented fixed-work phase counters',native_abi=11,bytecode_version=7,final_source_sha256={str(p.relative_to(R)):sha(p) for p in [R/'Makefile',R/'quickjs-asm-properties-runtime.inc',R/'tests/test_asm_sparse.c',*sorted((R/'tools/asmgen').glob('*.py'))]},files=manifest),indent=2)+'\n')
print('ARCHIVED',len(manifest),'files',sum(x['bytes'] for x in manifest),'bytes; only handlers.o and the rebuilt archive symbol index differ in production archives',flush=True)
