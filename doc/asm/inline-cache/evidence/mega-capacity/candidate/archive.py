"""Export capacity candidate evidence alongside the accepted-runtime diagnosis."""
from pathlib import Path
import gzip,hashlib,json,subprocess
R=Path.cwd();O=R/'.obj-capacity';V=R.parent/'quickjs-llvm-ic-validity';D=V/'doc/asm/inline-cache/evidence/mega-capacity';D.mkdir(parents=True,exist_ok=True)
assert 'MEGA CAPACITY CORRECTNESS PASS' in (O/'queued-validation.log').read_text()
assert not subprocess.check_output(['git','diff','--name-only','--','quickjs.c','quickjs-ic-runtime.inc'])
assert b'diagnostic_tag' not in (R/'quickjs-ic.h').read_bytes()
assert len(json.loads((R/'.obj-cell-diag/calibration.json').read_text()))==144
assert len(json.loads((R/'.obj-cell-diag/workloads.json').read_text()))==24
phase=json.loads((O/'phase/results.json').read_text());assert len(phase['samples'])==48 and not phase['timing_accepted']
records=[]
def save(source,target):
    data=source.read_bytes();target=D/target;target.parent.mkdir(parents=True,exist_ok=True)
    if len(data)>100000:target=target.with_name(target.name+'.gz');target.write_bytes(gzip.compress(data,mtime=0))
    else:target.write_bytes(data)
    records.append(dict(source=str(source.relative_to(R)),artifact=str(target.relative_to(D)),bytes=len(data),raw_sha256=hashlib.sha256(data).hexdigest(),stored_sha256=hashlib.sha256(target.read_bytes()).hexdigest()))
for directory,category in [(O,Path('candidate')),(R/'.obj-cell-diag',Path('diagnostic'))]:
    for source in directory.rglob('*'):
        if not source.is_file() or source.suffix not in ('.py','.c','.h','.inc','.json','.log','.patch','.ll','.txt'):continue
        if '__pycache__' in source.parts or 'markers' in source.parts:continue
        save(source,category/source.relative_to(directory))
patch=subprocess.check_output(['git','diff','41e2552','--','quickjs-asm-layout.h','quickjs-ic.h','tools/asmgen/contract.json','tests/test_ic_megamorphic.c'])
(D/'capacity-source.patch.gz').write_bytes(gzip.compress(patch,mtime=0))
sources={name:hashlib.sha256((R/name).read_bytes()).hexdigest() for name in ['quickjs.c','quickjs-ic-runtime.inc','quickjs-ic.h','quickjs-asm-layout.h','tools/asmgen/contract.json','tests/test_ic_megamorphic.c']}
images=[]
for directory in [O/'plain',O/'tos',O/'c',R/'.obj-cell-diag',O/'phase']:
    for name in ['libquickjs.a','quickjs.o','octane','run-test262','fixed','calibrate','parent','current']:
        source=directory/name
        if source.exists():images.append(dict(path=str(source),sha256=hashlib.sha256(source.read_bytes()).hexdigest()))
manifest=dict(reference='41e2552 runtime 3012801 / 5ac716c',bytecode_version=7,private_contract=13,
              table_entries=dict(parent=[1024,512],current=[4096,1024]),table_bytes=dict(parent=98304,current=327680),
              decision='Experimental; correctness and counted work verified, formal scored performance acceptance pending',
              timing_accepted=False,source_hashes=sources,frozen_images=images,records=records,
              shared_status=str(R.parent/'PERF_STATUS.json'))
(D/'provenance.json').write_text(json.dumps(manifest,indent=2)+'\n')
for row in records:
    raw=(D/row['artifact']).read_bytes();assert hashlib.sha256(raw).hexdigest()==row['stored_sha256']
    if row['artifact'].endswith('.gz'):raw=gzip.decompress(raw)
    assert len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['raw_sha256']
print('ARCHIVED CAPACITY CANDIDATE',len(records),'lossless artifacts; timing still pending',flush=True)
