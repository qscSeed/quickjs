from pathlib import Path
import gzip,json,hashlib,shutil,subprocess
R=Path.cwd();O=R/'.obj-ic-poly-probe';E=R/'doc/asm/inline-cache/evidence/poly-count-range';E.mkdir(parents=True,exist_ok=True)
files=['archive.py','build.py','regression.py','validate.py','bytecode.py','asan.py','pgo-smoke.py','isolated.py','positions.py','positions-build.py','run-positions.py','calibrate-positions.py','positions-calibration.json','positions-calibration-corrected.log','range-code-equivalence.json','test262-results.json','asan-results.json','bytecode-results.json','compiler-tests.log','tests-plain.log','tests-tos.log','pgo-smoke.log','range/instructions/comparison-full.json']
(E/'rejected-count-range.patch.gz').write_bytes(gzip.compress((O/'rejected-count-range.patch').read_bytes(),mtime=0))
for f in files:
 p=E/f;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(O/f,p)
# Public evidence retains counts/scores/environment, but does not publish
# other applications' command-line arguments from the private process inventory.
def sanitize(x):
 if isinstance(x,list):return [sanitize(v) for v in x]
 if isinstance(x,dict):
  out={}
  for k,v in x.items():
   if k=='processes':
    lines=[]
    for line in v.splitlines():
     bits=line.split(maxsplit=3)
     if len(bits)==4:lines.append(' '.join(bits[:3])+(' [process command omitted]' if bits[0]!='PID' else ' COMMAND'))
    out[k]='\n'.join(lines)+'\n'
   else:out[k]=sanitize(v)
  return out
 return x
for f in ['isolated/results.json','position-results.json']:
 data=sanitize(json.loads((O/f).read_text()));p=E/(f+'.gz');p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(gzip.compress((json.dumps(data,separators=(',',':'))+'\n').encode(),mtime=0))
results=json.loads((O/'isolated/results.json').read_text());summary=results['summary'];(E/'scores.json').write_text(json.dumps(summary,indent=2)+'\n')
positions=json.loads((O/'position-results.json').read_text());(E/'positions.json').write_text(json.dumps([{k:r[k] for k in ('mode','groups')} for r in positions],indent=2)+'\n')
for mode in ('plain','tos'):
 for f in ('build.json','mapping.json'):
  p=E/'positions'/mode/f;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(O/'positions'/mode/f,p)
 for f in ('manifest.json',):
  m=json.loads((O/mode/'gen'/f).read_text());p=E/'candidate'/mode/'audit-summary.json';p.parent.mkdir(parents=True,exist_ok=True)
  p.write_text(json.dumps({k:v for k,v in m.items() if k!='functions'},indent=2)+'\n')
meta=dict(source_base='2d05995',retained_runtime='a250c7e',decision='REJECTED: no stable targeted gain and repeatable ordinary Gameboy loss; production patch restored',scored_samples=36,source_patch_sha256=hashlib.sha256((O/'rejected-count-range.patch').read_bytes()).hexdigest(),all_samples_preserved=True,public_process_commands='omitted from process inventories; pid/ppid/CPU retained; original inventories remain local',requires='frozen .obj-ic-decoder, .obj-ic-vector bytecodes and .obj-ic-slot-learning diagnostic inputs',local_results_sha256=hashlib.sha256((O/'isolated/results.json').read_bytes()).hexdigest(),upload_verified_commit='2d059953fee232970e23d79c4a05cbf7efe25ed5')
(E/'provenance.json').write_text(json.dumps(meta,indent=2)+'\n')
(E/'SHA256.json').write_text(json.dumps({str(p.relative_to(E)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(E.rglob('*')) if p.is_file() and p.name!='SHA256.json'},indent=2)+'\n')
print('ARCHIVED',sum(1 for p in E.rglob('*') if p.is_file()),'files',sum(p.stat().st_size for p in E.rglob('*') if p.is_file()),'bytes')
