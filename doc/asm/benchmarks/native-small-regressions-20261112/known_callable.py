#!/usr/bin/env python3
"""Private IR experiment: a successful compact call has an object callee."""
import argparse,hashlib,inspect,json,shutil,subprocess,sys
from pathlib import Path
root=Path.cwd();sys.path.insert(0,str(root/'tools/asmgen'))
import native_ir
from compiler import compile_handlers,tool
from operations import operations
p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--prefix',action='store_true');args=p.parse_args();out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
original=inspect.getsource(native_ir.invoke_cleanup)
needle="slot=p.address(cursor,index*16);value=p.value(slot);dead=p.dec(value)"
assert needle in original
edited=original.replace(needle,"slot=p.address(cursor,index*16);value=p.value(slot)\n            if index==0:value=(value[0],c(-1)) # successful invocation implies an object callee\n            dead=p.dec(value)")
if args.prefix:
    edited=edited.replace("    state=p.reg('state');end=p.reg('sp');done=p.block('arguments_released')","    initial=result is not None\n    state=p.reg('state');end=p.reg('sp');done=p.block('arguments_released')")
    at="    if unroll:\n"
    prefix='''    if not unroll and initial and op.name in ('call','call_method'):
        slots=2 if op.name=='call_method' else 1
        for index in range(slots):
            slot=p.address(cursor,index*16);value=p.value(slot)
            if index==slots-1:value=(value[0],c(-1))
            dead=p.dec(value)
            destroy,advance=p.block('destroy_prefix_'+str(index)),p.block('prefix_'+str(index)+'_released')
            p.branch(dead,destroy,advance);p.at(destroy)
            p.put(state,C['JS_ASM_SCRATCH']+16,result);p.store(state,C['JS_ASM_SCRATCH'],p.address(slot,16));p.service('destroy',value,'invoke_cleanup_'+op.name);p.at(advance)
        cursor=argv
'''
    assert at in edited;edited=edited.replace(at,prefix+at)
source=out/'invoke_cleanup.py';source.write_text(edited)
exec(compile(edited,str(source),'exec'),native_ir.__dict__)
contract=json.loads((root/'tools/asmgen/contract.json').read_text())
manifest=compile_handlers('clang',out/'generated',operations(),contract,subprocess.check_output(['clang','-dumpmachine'],text=True).strip(),cached=True,objdump=tool('llvm-objdump','clang'))
def run(cmd):return subprocess.check_output(list(map(str,cmd)),text=True,stderr=subprocess.STDOUT)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
run(['clang','-g','-I'+str(out/'generated'),'-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE','-c',root/'quickjs-asm-aarch64.S','-o',out/'quickjs-asm-aarch64.o'])
base=root/'.obj-native-ir/abi-final/tos';shutil.copy2(base/'libquickjs.a',out/'libquickjs.a');run(['ar','r',out/'libquickjs.a',out/'quickjs-asm-aarch64.o',out/'generated/handlers.o'])
cli=root.parent/'quickjs-llvm-handlers/.obj-handlerc-all-ir/stage1/tos';run(['clang','-g','-rdynamic','-o',out/'qjs',cli/'qjs.o',cli/'repl.o',out/'libquickjs.a','-lm','-lpthread','-ldl'])
run(['clang','-O2','-Wall','-Wextra','-Wno-unused-parameter','-Werror','-I.',root/'tools/octane-bytecode.c',out/'libquickjs.a','-lm','-lpthread','-ldl','-o',out/'runner'])
proof=json.loads((base.parent/'proof.json').read_text());flags=['-Werror=incompatible-pointer-types','-g','-O2','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="'+(root/'VERSION').read_text().strip()+'"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE']
key=hashlib.sha256(json.dumps([sha(root/'tests/test_asm_js_calls.c'),proof['C_source_sha256'],flags],sort_keys=True).encode()).hexdigest();obj=root/'.obj-layered/test-cache'/('js_calls-tos-'+key+'.o');assert obj.exists()
run(['clang','-g','-o',out/'js_calls',obj,out/'libquickjs.a','-lm','-lpthread','-ldl']);tests=[{'test':'calls','output':run([out/'js_calls'])}]
for test in ['frame_fallback','codegen','constructors','protocols']:
 tests.append({'test':test,'output':run([out/'qjs',root/('tests/test_asm_'+test+'.js')])})
record={'prefix_specialized':args.prefix,'experiment':('Successful call/call_method result paths release receiver/function prefixes separately; function slot refined to OBJECT, remaining arguments use the original range. Compact call0..3 also refine the function slot; destructor resumes unchanged.' if args.prefix else 'Only successful call0..3 result paths refine function slot tag to OBJECT; parameter slots and destructor-resume paths unchanged. Error result branches precede this refinement.'),'override_source_sha256':sha(source),'production_source_commit':run(['git','rev-parse','HEAD']).strip(),'input_library_sha256':sha(base/'libquickjs.a'),'qjs_sha256':sha(out/'qjs'),'handler_object_sha256':sha(out/'generated/handlers.o'),'audit':manifest['object_audit'],'tests':tests}
(out/'proof.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record,indent=2))
