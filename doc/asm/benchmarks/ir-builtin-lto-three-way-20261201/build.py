"""Build frozen C/index/direct implementations with full C+handler LTO."""
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import time

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / '.obj-lto-three'
REVISIONS = {'c': 'a607480', 'index': '1b60508', 'direct': 'f735dff'}
OUT.mkdir(exist_ok=True)
records = json.loads((OUT/'commands.json').read_text()) if (OUT/'commands.json').exists() else []
def digest(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(label, command, cwd=ROOT, stdin=None):
    print(label, flush=True)
    started = time.monotonic()
    r = subprocess.run(list(map(str, command)), cwd=cwd, input=stdin,
                       capture_output=True, text=True, timeout=900)
    log = OUT / 'logs' / (label + '.log')
    log.parent.mkdir(exist_ok=True)
    log.write_text(r.stdout + r.stderr)
    records.append({'label': label, 'command': list(map(str,command)), 'cwd': str(cwd),
        'returncode': r.returncode, 'elapsed_seconds': time.monotonic()-started, 'log': str(log)})
    (OUT / 'commands.json').write_text(json.dumps(records,indent=2)+'\n')
    if r.returncode: raise RuntimeError(label + '\n' + (r.stdout+r.stderr)[-5000:])
    return r.stdout

for kind, rev in REVISIONS.items():
    source = OUT / ('source-' + kind)
    if not source.exists():
        source.mkdir()
        archive = subprocess.check_output(['git','archive',rev],cwd=ROOT)
        with tarfile.open(fileobj=io.BytesIO(archive)) as t:
            t.extractall(source, filter='data')

kind = sys.argv[1]
mode = sys.argv[2]
source = OUT / ('source-' + kind)
work = OUT / (mode + '-' + kind)
work.mkdir(exist_ok=True)
objects = work / 'objects'
flags = ['CONFIG_CLANG=y','CONFIG_LTO=y','CONFIG_ASM_AARCH64=y',
    'CONFIG_ASM_TOS_CACHE='+('y' if mode=='tos' else ''), 'CONFIG_ASM_TRACE=',
    'ASM_INLINE_CALLS=','ASM_CAPTURED_FUSION=','PGO_GENERATE=','PGO_USE=',
    'ASM_PGO_GENERATE=','ASM_PGO_USE=','OBJDIR='+str(objects)]
run(mode+'-'+kind+'-make',['make','-j4',*flags,'libquickjs.lto.a'],source)
shutil.copy2(source/'libquickjs.lto.a',work/'libquickjs.native-handlers.a')
recipe='.PHONY: object-list\nobject-list:\n\t@printf "%s\\n" $(QJS_LIB_OBJS)\n'
members=run(mode+'-'+kind+'-members',['make','-s','--no-print-directory','-f','Makefile','-f','-',*flags,'object-list'],source,recipe).splitlines()
assert len(members)==33
gen=objects/'generated'
manifest=json.loads((gen/'manifest.json').read_text())
ir=gen/'handlers.ll'
retained_ir=work/'handlers-retained.ll'
names=[f['name'] for f in manifest['functions']]
retained_ir.write_text(ir.read_text()+'\n@llvm.used = appending global ['+str(len(names))+' x ptr] ['+
    ', '.join('ptr @'+n for n in names)+'], section "llvm.metadata"\n')
bitcode=work/'handlers.bc.o'
run(mode+'-'+kind+'-handler-bitcode',['clang','-target','arm64-apple-darwin27.2.0','-O3',
    '-flto=full','-Wno-override-module','-mllvm','-enable-machine-outliner=never',
    '-c','-x','ir',retained_ir,'-o',bitcode],source)
assert bitcode.read_bytes()[:4] in (b'BC\xc0\xde',b'\xde\xc0\x17\x0b')
archive=work/'libquickjs.full-lto.a'
if archive.exists():archive.unlink()
new_members=[bitcode if m.endswith('/generated/handlers.o') else Path(m) for m in members]
run(mode+'-'+kind+'-archive',['ar','rcs',archive,*new_members],source)
runner=work/'runner'
merged=work/'runner-lto.o'
asm=objects/'quickjs-asm-aarch64.o'
run(mode+'-'+kind+'-link',['clang','-O2','-g','-flto=full','-I.',
    'tools/octane-bytecode.c',archive,'-lm','-lpthread','-ldl',
    '-Wl,-object_path_lto,'+str(merged),'-Wl,-map,'+str(work/'runner.map'),'-o',runner],source)
assert merged.exists()
print('LINKED',mode,kind,flush=True)
(work/'build.json').write_text(json.dumps({'revision':REVISIONS[kind], 'kind':kind,'mode':mode,
    'members':{str(p):digest(p) for p in new_members},'handler_ir_sha256':digest(ir),
    'retention':'llvm.used for every externally entered handler and continuation',
    'retained_ir_sha256':digest(retained_ir),
    'manifest':manifest,'runner_sha256':digest(runner),'LTO':'full C and generated handlers',
    'pgo':False,'C':'O2','handlers':'O3','merged_object':str(merged)},indent=2)+'\n')
