"""Archive the counted study under the shared lock, then restore runtime files."""
from pathlib import Path
import gzip,hashlib,json,subprocess
R=Path(__file__).resolve().parents[1];O=R/'.obj-cell-diag';D=R/'doc/asm/inline-cache/evidence/cell-lifetimes';D.mkdir(parents=True,exist_ok=True)
assert len(json.loads((O/'calibration.json').read_text()))==144
assert len(json.loads((O/'workloads.json').read_text()))==24
for path,digest in json.loads((O/'source-hashes.json').read_text()).items():assert hashlib.sha256((R/path).read_bytes()).hexdigest()==digest,path
patch=(O/'final-source.patch').read_bytes()
assert patch==subprocess.check_output(['git','-C',str(R),'diff','--','quickjs.c','quickjs-ic-runtime.inc','quickjs-ic.h'])
records=[]
for source in O.rglob('*'):
    if not source.is_file() or source.suffix not in ('.py','.c','.h','.inc','.json','.log','.patch'):continue
    if '__pycache__' in source.parts:continue
    data=source.read_bytes();target=D/source.relative_to(O);target.parent.mkdir(parents=True,exist_ok=True)
    if len(data)>100000:target=target.with_name(target.name+'.gz');target.write_bytes(gzip.compress(data,mtime=0))
    else:target.write_bytes(data)
    records.append(dict(source=str(source.relative_to(R)),artifact=str(target.relative_to(D)),bytes=len(data),raw_sha256=hashlib.sha256(data).hexdigest(),stored_sha256=hashlib.sha256(target.read_bytes()).hexdigest()))
images=[]
for folder in [O,O/'round1']:
    for name in ['fixed','calibrate','libquickjs.a','quickjs.o']:
        source=folder/name
        if source.exists():images.append(dict(path=str(source),sha256=hashlib.sha256(source.read_bytes()).hexdigest()))
provenance=dict(reference='41e2552 (production runtime 3012801 / 5ac716c)',bytecode_version=7,contract=11,
                scope='UNSCORED C cell allocation/release/invalidation and independent live owner enumeration; selected setup/teardown included; no performance acceptance',
                native_members='Unchanged against frozen accepted .obj-sparse/tos/libquickjs.a; full member-comparison.json excludes only quickjs.o and archive symbol index',
                calibrations=144,workloads=24,records=records,frozen_images=images,
                shared_status=str(R.parent/'PERF_STATUS.json'))
(D/'provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
for row in records:
    data=(D/row['artifact']).read_bytes();assert hashlib.sha256(data).hexdigest()==row['stored_sha256']
    raw=gzip.decompress(data) if row['artifact'].endswith('.gz') else data
    assert hashlib.sha256(raw).hexdigest()==row['raw_sha256'] and len(raw)==row['bytes']
subprocess.run(['git','-C',str(R),'restore','--source=HEAD','--','quickjs.c','quickjs-ic.h','quickjs-ic-runtime.inc'],check=True)
assert not subprocess.check_output(['git','-C',str(R),'diff','--name-only','--','quickjs.c','quickjs-ic.h','quickjs-ic-runtime.inc'])
print('ARCHIVED AND VERIFIED',len(records),'artifacts; diagnostic runtime hooks restored to accepted production',flush=True)
