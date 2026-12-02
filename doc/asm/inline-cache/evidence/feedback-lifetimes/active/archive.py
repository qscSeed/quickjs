"""Run under the shared build lock after measurements; retain every raw sample."""
from pathlib import Path
import gzip,hashlib,json,shutil,subprocess
R=Path.cwd();D=R/'doc/asm/inline-cache/evidence/feedback-lifetimes';D.mkdir(parents=True,exist_ok=True)
records=[]
def copy(source,target,compressed=False):
    source=R/source;target=D/target
    if not source.exists():return
    target.parent.mkdir(parents=True,exist_ok=True);data=source.read_bytes()
    if compressed:
        target=target.with_name(target.name+'.gz');target.write_bytes(gzip.compress(data,mtime=0))
    else:target.write_bytes(data)
    records.append(dict(source=str(source.relative_to(R)),artifact=str(target.relative_to(D)),
                        bytes=len(data),source_sha256=hashlib.sha256(data).hexdigest(),
                        stored_sha256=hashlib.sha256(target.read_bytes()).hexdigest()))
for category,folder in [('diagnostic','.obj-feedback'),('conjoined','.obj-probe-guard'),('active','.obj-active-guard')]:
    directory=R/folder
    for file in directory.glob('*'):
        if file.is_file() and file.suffix in ('.py','.c','.inc','.json','.log'):
            copy(file.relative_to(R),Path(category)/file.name,compressed=file.stat().st_size>300000)
    for subdir in ['source','phase','targeted','preflight']:
        for file in (directory/subdir).rglob('*'):
            if file.is_file() and file.suffix in ('.py','.json','.log','.patch'):
                copy(file.relative_to(R),Path(category)/file.relative_to(directory),compressed=file.stat().st_size>300000)
    for mode in ['plain','tos']:
        for name in ['errors.txt','test262.log']:
            file=directory/mode/name
            copy(file.relative_to(R),Path(category)/mode/name)
        for name in ['manifest.json','handlers.ll','quickjs-asm-generated.S.inc']:
            file=directory/mode/'gen'/name
            copy(file.relative_to(R),Path(category)/mode/'gen'/name,compressed=True)
    if category=='diagnostic':
        for name in ['manifest.json','handlers.ll']:
            file=directory/'gen'/name
            copy(file.relative_to(R),Path(category)/'gen'/name,compressed=True)
patch=subprocess.check_output(['git','diff','3012801','--','quickjs-asm-layout.h','quickjs-ic.h','quickjs-ic-runtime.inc','tools/asmgen/contract.json','tools/asmgen/feedback_ir.py','tests/test_ic_decode.c','tests/test_ic_feedback.c'])
(D/'active/current-source.patch.gz').write_bytes(gzip.compress(patch,mtime=0))
copy(Path('tools/asmgen/test_empty_guard.py'),Path('active/source/tools/asmgen/test_empty_guard.py'))
frozen=[]
for folder in ['.obj-feedback','.obj-probe-guard','.obj-active-guard']:
    for pattern in ['fixed','calibrate','libquickjs.a','gen/handlers.o','*/libquickjs.a','*/octane','*/run-test262','phase/parent','phase/current']:
        for file in (R/folder).glob(pattern):
            if file.is_file():frozen.append(dict(path=str(file),bytes=file.stat().st_size,sha256=hashlib.sha256(file.read_bytes()).hexdigest()))
provenance=dict(reference_commit='3012801c941ce0230015a5c76ed56f0e721b6f53',
                reference_runtime='5ac716cc2aa7367e46e75aa86f313f3261533d87',
                bytecode_version=7,diagnostic_contract=11,active_contract=12,
                diagnostic_scope='Exact lifetime IR vector queries; unscored; allocation cohort includes queries until free/dump; selected wrapper includes setup/teardown',
                conjoined_decision='Restored; small fixed-work changes; scored cohort invalid due to GUI interference, all24 samples retained',
                active_decision='Correctness verified; consult report for performance acceptance; no automatic production promotion',
                shared_status=str(R.parent/'PERF_STATUS.json'),source_artifacts=records,frozen_images=frozen)
(D/'provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
print('ARCHIVED',len(records),'lossless source/log/data artifacts and',len(frozen),'frozen image hashes',flush=True)
