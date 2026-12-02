from pathlib import Path
import gzip,json,hashlib,shutil,subprocess
R=Path.cwd();O=R/'.obj-ic-primary-publication';E=R/'doc/asm/inline-cache/evidence/cold-primary-publication';E.mkdir(parents=True,exist_ok=True)
files=['archive.py','build.py','build.json','counts.py','counts-Gameboy.py','regression.py','remaining.py','validate-all.py','validate.py','asan.py','isolated.py','octane.py','measure.py','control.py','control.json','archive-member-equivalence.json','test262-results.json','asan-results.json','smoke-plain.log','smoke-tos.log','remaining-plain-final.log','remaining-tos-final.log','asan.log','test262.log','counts.log','counts-Gameboy.log','measure-environment.json']
for f in files:
 d=E/f;d.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(O/f,d)
patch=(O/'candidate-source.patch').read_bytes();(E/'candidate-source.patch.gz').write_bytes(gzip.compress(patch,mtime=0))
for f in ['full-octane/results.json','full-octane/interference-watch.json','isolated/results.json','counts.json','counts-Gameboy.json','full-octane-interrupted-1/interference.json']:
 p=E/(f+'.gz');p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(gzip.compress((O/f).read_bytes(),mtime=0))
r=json.loads((O/'full-octane/results.json').read_text());summary={k:r[k] for k in ('summary','contrasts')};(E/'scores.json').write_text(json.dumps(summary,indent=2)+'\n')
watch=json.loads((O/'full-octane/interference-watch.json').read_text());assert len(r['samples'])==18 and max(x['rg_count'] for x in watch)==0
meta=dict(source_base='c5fada5',parent_native='a250c7e',accepted_original='68a1166',decision='retain cold publication policy; no layout, ABI, bytecode format or generated-handler changes',rounds=3,full_samples=18,pgo=False,lto=False,interference_watch_samples=len(watch),max_rg=0,source_patch_sha256=hashlib.sha256(patch).hexdigest(),environment=json.loads((O/'measure-environment.json').read_text()),scope='All score samples preserved. Earlier interrupted cohort excluded as a whole due externally observed 341 VS Code rg processes / 804.9 percent sampled CPU. No accepted-cohort sample dropped.')
(E/'provenance.json').write_text(json.dumps(meta,indent=2)+'\n')
(E/'SHA256.json').write_text(json.dumps({str(p.relative_to(E)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(E.rglob('*')) if p.is_file() and p.name!='SHA256.json'},indent=2)+'\n')
print('ARCHIVED',sum(1 for p in E.rglob('*') if p.is_file()),'files',sum(p.stat().st_size for p in E.rglob('*') if p.is_file()),'bytes')
