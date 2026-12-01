import hashlib
import inspect
import json
from pathlib import Path
import shutil
import subprocess
import sys
import textwrap

ROOT=Path(__file__).resolve().parents[4]
OUT=ROOT/'.obj-lto-three'
kind,mode=sys.argv[1:3]
source=OUT/('source-'+kind)
work=OUT/(mode+'-'+kind)
sys.path.insert(0,str(source/'tools/asmgen'))
from objectfile import ObjectFile,fix_root_cfi
import objectfile
import audit
# Mixed LTO objects have much larger string tables than handler-only objects.
# Read each symbol name up to its first terminator, without splitting the tail.
method=textwrap.dedent(inspect.getsource(ObjectFile.macho)).replace(
    "bytes(strings[index:]).split(b'\\0')[0].decode()",
    "bytes(strings[index:strings.find(b'\\0',index)]).decode()")
namespace=dict(objectfile.__dict__)
exec(method,namespace)
ObjectFile.macho=namespace['macho']
contract=json.loads((source/'tools/asmgen/contract.json').read_text())
manifest=json.loads((work/'objects/generated/manifest.json').read_text())
prefixes=('_qjs_asm_handler_','_qjs_bc_cached_','_qjs_bc_resume_')

class MixedObject(ObjectFile):
    """Teach the existing audit the ends of handlers in mixed C/handler text."""
    def __init__(self,data):
        super().__init__(data)
        for index,(n,(a,s)) in enumerate(list(self.symbols.items())):
            if s=='__text' and n.startswith('_') and not n.startswith(prefixes+('_qjs_bc_exit_',)):
                self.symbols['_qjs_bc_resume_lto_C_boundary_'+str(index)]=(a,s)
audit.ObjectFile=MixedObject

logs=json.loads((work/'validation.json').read_text()) if (work/'validation.json').exists() else {}
def run(label,cmd,cwd=source):
    print(mode+'-'+kind+'-'+label,flush=True)
    p=subprocess.run(list(map(str,cmd)),cwd=cwd,capture_output=True,text=True,timeout=900)
    logs[label]={'command':list(map(str,cmd)),'returncode':p.returncode,'stdout':p.stdout,'stderr':p.stderr}
    (work/'validation.json').write_text(json.dumps(logs,indent=2)+'\n')
    if p.returncode:raise RuntimeError(label+'\n'+(p.stdout+p.stderr)[-3500:])
    return p.stdout

objdump=subprocess.check_output(['xcrun','--find','llvm-objdump'],text=True).strip()
asm=work/'objects/quickjs-asm-aarch64.o'
archive=work/'libquickjs.full-lto.a'
libs=['-lm','-lpthread','-ldl']
def finish(label,merged,executable,native=()):
    obj=ObjectFile(merged.read_bytes())
    before=hashlib.sha256(obj.data[obj.sections['__text'].offset:obj.sections['__text'].offset+obj.sections['__text'].size]).hexdigest()
    cfi=fix_root_cfi(obj,len(manifest['functions']),contract['handler_abi']['root_frame'])
    fixed=merged.with_name(merged.stem+'-fixed.o')
    fixed.write_bytes(obj.data)
    after=hashlib.sha256(obj.data[obj.sections['__text'].offset:obj.sections['__text'].offset+obj.sections['__text'].size]).hexdigest()
    assert before==after
    result=audit.audit_object(fixed,manifest['functions'],objdump)
    logs[label+'-audit']={'cfi':cfi,'machine_code':result,'text_unchanged_by_cfi_fix':before==after}
    run(label+'-final-link',['clang','-g',fixed,asm,*native,*libs,'-o',executable])

finish('runner',work/'runner-lto.o',work/'runner')
assert run('backend',[work/'runner','--backend']).strip()==('aarch64-asm-tos' if mode=='tos' else 'aarch64-asm')
flags=['-O2','-g','-flto=full','-fwrapv','-funsigned-char','-D_GNU_SOURCE',
    '-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']
if mode=='tos':flags+=['-DCONFIG_ASM_TOS_CACHE']
shell=work/'qjs.o'
run('shell-compile',['clang',*flags,'-c','qjs.c','-o',shell])
repl=ROOT.parent/'quickjs-llvm-baselines/.obj-octane-whole-pgo-20261116/retry'/mode/'off/repl.o'
merged=work/'qjs-lto.o'
run('shell-lto',['clang','-O2','-g','-flto=full','-rdynamic',shell,repl,archive,*libs,
    '-Wl,-object_path_lto,'+str(merged),'-o',work/'qjs-stage1'])
finish('qjs',merged,work/'qjs',[repl])
for name in ['test_asm_builtin_calls','test_builtin','test_asm_frame_fallback','test_asm_apply_paths','test_asm_codegen','test_asm_cached_properties','test_asm_numeric_paths','test_language','test_closure']:
    run(name,[work/'qjs','--std',ROOT/'tests'/(name+'.js')])
print('VALIDATED',mode,kind,flush=True)
proof=json.loads((work/'build.json').read_text())
proof.update(final_runner_sha256=hashlib.sha256((work/'runner').read_bytes()).hexdigest(),
    final_qjs_sha256=hashlib.sha256((work/'qjs').read_bytes()).hexdigest(),validation=logs)
(work/'proof.json').write_text(json.dumps(proof,indent=2)+'\n')
