"""Build matched off/train/use modes in a private source snapshot."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

root=Path.cwd()
out=root/'.obj-octane-whole-pgo-20261116/retry'
source=out/'source'
bytecode=(root.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode').resolve()
sys.path.insert(0,str(source/'tools/asmgen'))
from compiler import tool
from objectfile import ObjectFile

env={**os.environ,'TZ':'UTC'}
records=[]
digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
profdata=tool('llvm-profdata','clang')
tests=('raw','js_calls','refcount','interrupt')
proof=json.loads((out/'source-proof.json').read_text())
proof['training']='one complete Octane run per mode plus small correctness and qjsc hello workloads; bootstrap profiles excluded'
(out/'source-proof.json').write_text(json.dumps(proof,indent=2)+'\n')

def run(label,command,cwd=source,environment=env,input=None,timeout=1200):
    print(label,flush=True)
    r=subprocess.run(list(map(str,command)),cwd=cwd,env=environment,input=input,
                     capture_output=True,text=True,timeout=timeout)
    log=out/'logs'/(label+'.log');log.parent.mkdir(exist_ok=True)
    log.write_text(r.stdout+r.stderr)
    records.append({'label':label,'command':list(map(str,command)),'cwd':str(cwd),
                    'returncode':r.returncode,'LLVM_PROFILE_FILE':environment.get('LLVM_PROFILE_FILE'),
                    'log':str(log)})
    (out/'commands.json').write_text(json.dumps(records,indent=2)+'\n')
    if r.returncode:raise RuntimeError(label+' failed\n'+(r.stdout+r.stderr)[-3500:])
    return r.stdout

for mode in ('plain','tos'):
    work=out/mode;work.mkdir()
    for sub in ('bin','bootstrap','aux'):(work/sub).mkdir()
    bootstrap={**env,'LLVM_PROFILE_FILE':str(work/'bootstrap/%p-%m.profraw')}
    aux={**env,'LLVM_PROFILE_FILE':str(work/'aux/%p-%m.profraw')}
    common=['CONFIG_CLANG=y','CONFIG_ASM_AARCH64=y','CONFIG_ASM_TOS_CACHE='+('y' if mode=='tos' else ''),
            'CONFIG_LTO=','CONFIG_ASM_TRACE=','ASM_INLINE_CALLS=','ASM_CAPTURED_FUSION=',
            'ASM_PGO_GENERATE=','ASM_PGO_USE=']
    # PGO_* derives ASM_PGO_* in Make; do not override those derived values.
    common=common[:-2]

    def build(phase):
        objects=work/phase
        flags=[*common,'OBJDIR='+str(objects)]
        if phase=='train':flags+=['PGO_GENERATE=y','PGO_USE=']
        elif phase=='use':flags+=['PGO_GENERATE=','PGO_USE='+str(work/'merged.profdata')]
        else:flags+=['PGO_GENERATE=','PGO_USE=']
        targets=['qjs','qjsc','libquickjs.a',*[str(objects/('test_asm_'+n)) for n in tests]]
        run(mode+'-'+phase+'-make',['make','-j6',*flags,*targets],environment=bootstrap)
        shutil.copy2(source/'.quickjs-build-config',work/(phase+'-build-config.txt'))
        for name in ('qjs','qjsc'):
            shutil.copy2(source/name,work/'bin'/(phase+'-'+name))
        shutil.copy2(source/'libquickjs.a',objects/'libquickjs.a')
        for n in tests:shutil.copy2(objects/('test_asm_'+n),work/'bin'/(phase+'-'+n))
        recipe='.PHONY: pgo-object-list\npgo-object-list:\n\t@printf "%s\\n" $(QJS_LIB_OBJS)\n'
        members=run(mode+'-'+phase+'-members',['make','-s','--no-print-directory','-f','Makefile','-f','-',
                                             *flags,'pgo-object-list'],input=recipe,environment=bootstrap).splitlines()
        objects_record={}
        for name in members:
            obj=ObjectFile(Path(name).read_bytes())
            counters=[n for n in obj.sections if 'prf_cnts' in n]
            if phase!='train':assert not counters,(phase,name)
            objects_record[name]={'sha256':digest(name),'counter_sections':counters}
        (work/(phase+'-objects.json')).write_text(json.dumps(objects_record,indent=2)+'\n')
        profile_flags=(['-fprofile-generate'] if phase=='train' else
                       ['-fprofile-use='+str(work/'merged.profdata'),'-Werror=profile-instr-out-of-date'] if phase=='use' else [])
        runner=work/'bin'/(phase+'-runner')
        run(mode+'-'+phase+'-runner-build',['clang','-O2','-Wall','-Wextra','-Wno-unused-parameter','-Werror','-I.',
            *profile_flags,'tools/octane-bytecode.c',objects/'libquickjs.a','-lm','-lpthread','-ldl','-o',runner],environment=bootstrap)
        for executable in (runner,work/'bin'/(phase+'-qjs'),work/'bin'/(phase+'-qjsc')):
            has_counters=any('prf_cnts' in n for n in ObjectFile(executable.read_bytes()).sections)
            assert has_counters==(phase=='train'),executable
        manifest=json.loads((objects/'generated/manifest.json').read_text())
        assert manifest['generated_runtime_handlers']==250 and manifest['remaining_runtime_handlers']==0
        assert not manifest['captured_branch_fusion'] and not manifest['inline_compact_calls']
        assert '-O3' in manifest['command'] and manifest['extra_runtime_calls']==0
        assert manifest['object_audit']['normal_calls']==0
        if phase=='use':assert manifest['profile_sha256']==digest(work/'merged.profdata')
        return objects,runner

    off,off_runner=build('off')
    train,train_runner=build('train')
    run(mode+'-octane-training',['python3','tools/handlerc.py','train','--binary',train_runner,
        '--manifest',train/'generated/manifest.json','--output',work/'octane.profdata','--','--run',bytecode])
    for name in ('test_asm_codegen.js','test_language.js','test_closure.js'):
        run(mode+'-training-'+name,[work/'bin/train-qjs',str(source/'tests'/name)],environment=aux)
    for name in tests:run(mode+'-training-'+name,[work/'bin'/('train-'+name)],environment=aux)
    hello=work/'hello.js';hello.write_text('print(40 + 2);\n')
    run(mode+'-training-qjsc',[source/'qjsc','-o',work/'bin/training-hello',hello],environment=aux)
    assert run(mode+'-training-hello',[work/'bin/training-hello'],environment=aux).strip()=='42'
    raw=sorted((work/'aux').glob('*.profraw'));assert raw
    run(mode+'-merge-profile',[profdata,'merge',work/'octane.profdata',*raw,'-o',work/'merged.profdata'])
    run(mode+'-profile-counts',[profdata,'show','--all-functions','--counts',work/'merged.profdata'])
    use,use_runner=build('use')
    for phase in ('off','use'):
        qjs=work/'bin'/(phase+'-qjs')
        for name in tests:run(mode+'-'+phase+'-check-'+name,[work/'bin'/(phase+'-'+name)])
        directed=('captured_cache','numeric_paths','indexed_paths','codegen','cached_properties','tos',
                  'protocols','inline_calls','frame_fallback','fast_paths','constructors')
        for name in directed:
            run(mode+'-'+phase+'-check-asm-'+name,[qjs,str(source/'tests'/('test_asm_'+name+'.js'))])
        for name in ('language','closure','loop','bigint'):
            run(mode+'-'+phase+'-check-'+name,[qjs,str(source/'tests'/('test_'+name+'.js'))])
        run(mode+'-'+phase+'-check-builtin',[qjs,'--std',str(source/'tests/test_builtin.js')])
        run(mode+'-'+phase+'-check-intl',[qjs,'--experimental',str(source/'tests/test_intl.js')])
    run(mode+'-use-qjsc',[source/'qjsc','-o',work/'bin/use-hello',hello])
    assert run(mode+'-use-hello',[work/'bin/use-hello']).strip()=='42'
    manifest=json.loads((use/'generated/manifest.json').read_text())
    (work/'proof.json').write_text(json.dumps({'mode':mode,'engine_commit':proof['engine_commit'],
        'scope':'C translation units plus generated handlers; ordinary and cached trained separately',
        'handlers':'O3','C':'O2','LTO':False,'inline_calls':False,'captured_fusion':False,
        'profile_sha256':digest(work/'merged.profdata'),'octane_profile_sha256':digest(work/'octane.profdata'),
        'aux_raw_sha256':{p.name:digest(p) for p in raw},'bootstrap_profiles_included':False,
        'binaries':{p.name:digest(p) for p in (work/'bin').iterdir() if p.is_file()},
        'use_native_audit':manifest['object_audit'],'use_unwind_audit':manifest['unwind_audit']},indent=2)+'\n')
    print(mode+' PREPARED',flush=True)
(out/'prepare-complete.json').write_text(json.dumps({'complete':True,'modes':['plain','tos']},indent=2)+'\n')
print('ALL_PREPARED',flush=True)
