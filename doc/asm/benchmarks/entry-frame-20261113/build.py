#!/usr/bin/env python3
"""Freeze entry-frame changes, rebuilding the C core against its private ABI.

Run from the repair worktree. Native compilation/smoke only; never invoke this
while a timing batch is running. The C source gate prevents stale-C reuse.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path
import shutil
import subprocess
import time

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('output',type=Path)
p.add_argument('--artifact-root',type=Path,required=True,help='original handler worktree with frozen O3 C libraries')
p.add_argument('--C-source-commit',default='e05db22',dest='C_commit')
p.add_argument('--inline-compact-calls',action='store_true')
a=p.parse_args();root=Path.cwd();out=a.output.resolve();origin=a.artifact_root.resolve()
out.mkdir(parents=True,exist_ok=False)
def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def run(cmd):
    r=subprocess.run(list(map(str,cmd)),capture_output=True,text=True)
    if r.returncode:raise RuntimeError(' '.join(map(str,cmd))+'\n'+r.stdout+r.stderr)
    return r.stdout
names=run(['git','ls-files']).splitlines()
C_files=[n for n in names if n.endswith(('.c','.h','.inc')) and not n.endswith('.S.inc')
         and n.split('/')[0] not in ('tools','tests','doc','examples')]
C_hashes={}
assembler_changes={}
for name in C_files:
    expected=subprocess.check_output(['git','show',a.C_commit+':'+name])
    actual=(root/name).read_bytes()
    if expected!=actual:
        if name not in ('quickjs.c','quickjs-asm.h','quickjs-asm-layout.h','quickjs-asm-layout.inc'):
            raise RuntimeError('unrelated C source changed: '+name)
        assembler_changes[name]={'before_sha256':hashlib.sha256(expected).hexdigest(),
                                'after_sha256':hashlib.sha256(actual).hexdigest()}
    C_hashes[name]=hashlib.sha256(actual).hexdigest()
cache=root/'.obj-layered/test-cache';cache.mkdir(parents=True,exist_ok=True)
proof={'accepted_parent':run(['git','rev-parse','HEAD']).strip(),'C_source_commit':a.C_commit,
       'C_source_sha256':C_hashes,'profile':'off','LTO':False,'handler_optimization':'O3',
       'C_optimization':'O2','inline_compact_calls':a.inline_compact_calls,'started':time.strftime('%Y-%m-%dT%H:%M:%S%z'),'modes':{}}
if assembler_changes:proof['rebuilt_C_core_changes']=assembler_changes
# Candidate groups may be frozen before their parent is accepted. Retain the
# exact native generator/ABI inputs independently of the current Git HEAD.
inputs=[*root.glob('quickjs-asm*'),*root.glob('tools/asmgen/*.py'),root/'tools/asmgen/contract.json',
        root/'tests/test_asm_raw.c',root/'tests/test_asm_js_calls.c',root/'tools/octane-bytecode.c']
proof['native_source_sha256']={str(f.relative_to(root)):digest(f) for f in inputs if f.is_file()}
version=(root/'VERSION').read_text().strip()
for mode in ('plain','tos'):
    path=out/mode;path.mkdir()
    generate=['python3','tools/asmgen/generate.py','--check','--output-dir',path/'generated']
    if mode=='tos':generate.append('--tos')
    if a.inline_compact_calls:generate.append('--inline-compact-calls')
    run(generate)
    flags=['-DCONFIG_ASM_AARCH64']+(['-DCONFIG_ASM_TOS_CACHE'] if mode=='tos' else [])
    run(['clang','-g','-I'+str(path/'generated'),*flags,'-c','quickjs-asm-aarch64.S','-o',path/'quickjs-asm-aarch64.o'])
    library=origin/'.obj-handlerc-o3'/mode/'libquickjs.a'
    shutil.copy2(library,path/'libquickjs.a')
    core_flags=['-g','-O2','-fwrapv','-funsigned-char','-D_GNU_SOURCE',
                '-DCONFIG_VERSION="'+version+'"','-DCONFIG_TEMPORAL_INTL',*flags]
    run(['clang',*core_flags,'-c','quickjs.c','-o',path/'quickjs.o'])
    run(['ar','r',path/'libquickjs.a',path/'quickjs.o'])
    run(['ar','r',path/'libquickjs.a',path/'quickjs-asm-aarch64.o',path/'generated/handlers.o'])
    base=origin/'.obj-handlerc-all-ir/stage1'/mode
    run(['clang','-g','-rdynamic','-o',path/'qjs',base/'qjs.o',base/'repl.o',path/'libquickjs.a','-lm','-lpthread','-ldl'])
    test_flags=['-Werror=incompatible-pointer-types','-g','-O2','-fwrapv','-funsigned-char','-D_GNU_SOURCE',
                '-DCONFIG_VERSION="'+version+'"','-DCONFIG_TEMPORAL_INTL',*flags]
    for test in ('raw','js_calls'):
        source=Path('tests/test_asm_'+test+'.c')
        key=hashlib.sha256(json.dumps([digest(source),C_hashes,test_flags],sort_keys=True).encode()).hexdigest()
        obj=cache/(test+'-'+mode+'-'+key+'.o')
        if not obj.exists():run(['clang',*test_flags,'-c',source,'-o',obj])
        run(['clang','-g','-o',path/test,obj,path/'libquickjs.a','-lm','-lpthread','-ldl'])
    run(['clang','-O2','-Wall','-Wextra','-Wno-unused-parameter','-Werror','-I.',
         'tools/octane-bytecode.c',path/'libquickjs.a','-lm','-lpthread','-ldl','-o',path/'runner'])
    manifest=json.loads((path/'generated/manifest.json').read_text())
    assert manifest['profile']=='off' and '-O3' in manifest['command']
    tests=[]
    jobs=[('raw',[path/'raw']),('calls',[path/'js_calls'])]+[(n,[path/'qjs','tests/test_asm_'+n+'.js']) for n in ('codegen','tos','bindings','numeric_paths','protocols')]
    for name,cmd in jobs:
        text=run(cmd);tests.append({'name':name,'output':text,'returncode':0});print(mode,name,text[-110:].strip(),flush=True)
    proof['modes'][mode]={'tests':tests,'handlers':manifest['generated_runtime_handlers'],
        'audit':manifest['object_audit'],'object_sha256':manifest['object_sha256'],
        'runner_sha256':digest(path/'runner'),'C_library_source_sha256':digest(library),'rebuilt_C_core_sha256':digest(path/'quickjs.o')}
    (out/'proof.json').write_text(json.dumps(proof,indent=2)+'\n')
proof['finished']=time.strftime('%Y-%m-%dT%H:%M:%S%z')
(out/'proof.json').write_text(json.dumps(proof,indent=2)+'\n')
