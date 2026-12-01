"""Compile typed bytecode semantics to audited, linkable AArch64 objects."""
import hashlib
import fcntl
import os
import tempfile
from dataclasses import asdict
import json
from pathlib import Path
import re
import shutil
import subprocess
from operations import describe
from backend import LLVMModule
from bridges import generate as bridges
from objectfile import ObjectFile,fix_root_cfi
from audit import audit_object
from ir import CompileError

ROOT=Path(__file__).resolve().parents[2]


def tool(name,clang):
    candidate=Path(clang).resolve().parent/name
    if candidate.exists():return str(candidate)
    candidate=shutil.which(name)
    if candidate:return candidate
    if shutil.which('xcrun'):
        result=subprocess.run(['xcrun','--find',name],capture_output=True,text=True)
        if result.returncode==0:return result.stdout.strip()
    raise CompileError(f'{name} is required; install matching LLVM tools or select them explicitly')


def run(command):
    result=subprocess.run(command,capture_output=True,text=True)
    if result.returncode:
        raise CompileError('compiler command failed:\n'+' '.join(command)+'\n'+result.stderr)
    if result.stderr.strip():
        raise CompileError('unexpected compiler diagnostics:\n'+result.stderr)
    return result.stdout


def _compile_handlers(clang,output,operations,contract,target=None,cached=False,trace=False,
                     profile_generate=False,profile_use=None,objdump=None,inline_calls=False,captured_fusion=False):
    clang=shutil.which(clang) or clang
    target=target or subprocess.check_output([clang,'-dumpmachine'],text=True).strip()
    if target.split('-')[0] not in ('aarch64','arm64') or any(x in target for x in ('windows','win32')):
        raise CompileError('handler compiler supports little-endian AArch64 ELF and Mach-O only')
    if profile_generate and profile_use:
        raise CompileError('profile-generate and profile-use are mutually exclusive')
    output.mkdir(parents=True,exist_ok=True)
    registry={m[0]:(int(m[1]),int(m[2]),int(m[3]),m[4]) for m in re.findall(
        r'^(?:DEF|IC)\(\s*(\w+),\s*(\d+),\s*(\d+),\s*(\d+),\s*(\w+)\)',(ROOT/'quickjs-opcode.h').read_text(),re.M)}
    from operations import FEEDBACK_OPCODES
    registry={name:(size+4 if name in FEEDBACK_OPCODES else size,pop,push,fmt)
              for name,(size,pop,push,fmt) in registry.items()}
    if len({o.name for o in operations})!=len(operations):
        raise CompileError('duplicate operation')
    validation_specs=list(operations)
    if captured_fusion and cached and not trace and any(op.name=='if_false8' for op in operations):
        from captured_branch import candidate,TAIL
        if any(candidate(op) for op in operations):validation_specs.extend(TAIL)
    for op in validation_specs:
        if op.transient_push!=int(op.name=='gosub'):
            raise CompileError('transient finally marker differs from bytecode protocol: '+op.name)
        entry=registry.get(op.name)
        if not entry or entry[1:3]!=(op.pop,op.push):
            raise CompileError('stack effect differs from bytecode registry: '+op.name)
        if entry[0]-1!=op.pc_advance:
            raise CompileError('operand length differs from bytecode registry: '+op.name)
        if op.family in ('producer','store','checked_producer','checked_store','clear_frame') and op.decoder:
            expected={'loc':'u16','loc8':'u8','arg':'u16','var_ref':'u16',
                      'const':'u32','const8':'u8','i8':'i8','i16':'i16','i32':'i32'}.get(entry[3])
            if op.decoder!=expected:raise CompileError('decoder differs from bytecode format: '+op.name)
    atoms=re.findall(r'^(?:DEF|IC)\((\w+),',(ROOT/'quickjs-atom.h').read_text(),re.M)
    module=LLVMModule(contract,target,cached,trace,inline_calls)
    module.atoms={name:index+1 for index,name in enumerate(atoms)}
    module.length_atom=atoms.index('length')+1
    module.captured_fusion=captured_fusion and module.cached and any(op.name=='if_false8' for op in operations)
    programs=[]
    for op in operations:
        program=describe(op,contract['constants'],module.length_atom)
        programs.append(program)
        module.add(program,False)
        if module.cached:module.add(program,True)
    from native_ir import programs as native_programs
    from native_backend import add as add_native
    natives=native_programs(operations,contract['constants'],module.length_atom,module.cached)
    for program in natives:add_native(module,program)
    ir=module.text()
    ir_path=output/'handlers.ll'
    object_path=output/'handlers.o'
    ir_path.write_text(ir)
    flags=['-target',target,'-O3','-Wno-override-module',
           '-mllvm','-enable-machine-outliner=never']
    if profile_generate:flags.append('-fprofile-generate')
    if profile_use:flags+=['-fprofile-use='+str(Path(profile_use).resolve()),'-Werror=profile-instr-unprofiled','-Werror=profile-instr-out-of-date']
    command=[clang,*flags,'-c','-x','ir',str(ir_path),'-o',str(object_path)]
    run(command)
    # Profile instrumentation may execute before the inherited root CFI.
    # Normalize only its DWARF PC advances, preserving every object offset.
    obj=ObjectFile(object_path.read_bytes())
    cfi=fix_root_cfi(obj,len(module.manifest),contract['handler_abi']['root_frame'])
    object_path.write_bytes(obj.data)
    objdump=objdump or tool('llvm-objdump',clang)
    audit=audit_object(object_path,module.manifest,objdump,profile_generate)
    bridge=bridges(operations,module.apple,module.cached,trace,natives,module.inline_calls)
    (output/'quickjs-asm-generated.S.inc').write_text(bridge)
    (output/'source-map.json').write_text(json.dumps(module.source_map,indent=2)+'\n')
    manifest={'schema':2,'compiler':subprocess.check_output([clang,'--version'],text=True).splitlines()[0],
              'target':target,'cached':module.cached,'trace':trace,'inline_compact_calls':module.inline_calls,'static_branch_hints':False,
              'call_class_branch_weights':[9,1],
              'captured_branch_fusion':module.captured_fusion,
              'profile':'generate' if profile_generate else 'use' if profile_use else 'off',
              'profile_sha256':hashlib.sha256(Path(profile_use).read_bytes()).hexdigest() if profile_use else None,
              'ir_sha256':hashlib.sha256(ir.encode()).hexdigest(),
              'object_sha256':hashlib.sha256(object_path.read_bytes()).hexdigest(),
              'contract_sha256':hashlib.sha256(json.dumps(contract,sort_keys=True).encode()).hexdigest(),
              'generated_runtime_handlers':len(operations),'remaining_runtime_handlers':len(registry)-len(operations),
              'functions':module.manifest,'object_audit':audit,'unwind_audit':cfi,'extra_runtime_calls':0,
              'command':command,'semantics':{p.spec.name:{'blocks':len(p.blocks),'instructions':sum(len(b.instructions) for b in p.blocks)} for p in programs}}
    (output/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    return manifest


def compile_handlers(clang,output,operations,contract,target=None,cached=False,trace=False,
                     profile_generate=False,profile_use=None,objdump=None,inline_calls=False,captured_fusion=False):
    """Publish a verified artifact bundle atomically under a per-directory lock."""
    output=Path(output)
    output.mkdir(parents=True,exist_ok=True)
    clang=shutil.which(clang) or clang
    target=target or subprocess.check_output([clang,'-dumpmachine'],text=True).strip()
    compiler_version=subprocess.check_output([clang,'--version'],text=True)
    signature={'compiler':compiler_version,'clang':str(Path(clang).resolve()),'target':target,
               'cached':cached,'trace':trace,'inline_calls':inline_calls,'captured_fusion':captured_fusion,'generate':profile_generate,'contract':contract,
               'specs':[asdict(op) for op in operations],
               'profile':hashlib.sha256(Path(profile_use).read_bytes()).hexdigest() if profile_use else None,
               'sources':{p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in Path(__file__).parent.glob('*.py') if not p.name.startswith('test_')},
               'opcodes':hashlib.sha256((ROOT/'quickjs-opcode.h').read_bytes()).hexdigest(),
               'atoms':hashlib.sha256((ROOT/'quickjs-atom.h').read_bytes()).hexdigest()}
    fingerprint=hashlib.sha256(json.dumps(signature,sort_keys=True).encode()).hexdigest()
    with (output/'.compile.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        try:
            previous=json.loads((output/'manifest.json').read_text())
            if previous.get('fingerprint')==fingerprint and all(
                (output/name).exists() and hashlib.sha256((output/name).read_bytes()).hexdigest()==sha
                for name,sha in previous['artifacts'].items()):
                return previous
        except (OSError,ValueError,KeyError):
            pass
        with tempfile.TemporaryDirectory(prefix='.compile-',dir=output) as temporary:
            staging=Path(temporary)
            result=_compile_handlers(clang,staging,operations,contract,target,cached,trace,
                                     profile_generate,profile_use,objdump,inline_calls,captured_fusion)
            artifacts=['handlers.ll','handlers.o','quickjs-asm-generated.S.inc','source-map.json']
            result['fingerprint']=fingerprint
            result['artifacts']={name:hashlib.sha256((staging/name).read_bytes()).hexdigest() for name in artifacts}
            result['command']=[arg.replace(str(staging),str(output)) for arg in result['command']]
            (staging/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
            # The manifest is the commit marker. A failed compile never exposes
            # an unaudited object, and a deleted/corrupted artifact is rebuilt.
            for name in [*artifacts,'manifest.json']:
                os.replace(staging/name,output/name)
            return result
