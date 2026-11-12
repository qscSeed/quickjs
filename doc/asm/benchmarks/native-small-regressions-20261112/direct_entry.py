#!/usr/bin/env python3
"""Private ABI-equivalent direct-BL experiment; production sources untouched."""
import argparse,hashlib,json,re,shutil,subprocess
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--layout-control',action='store_true');a=p.parse_args();root=Path.cwd();base=root/'.obj-native-ir/abi-final/tos';out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(cmd):return subprocess.check_output(list(map(str,cmd)),text=True,stderr=subprocess.STDOUT)
shutil.copytree(base/'generated',out/'generated')
generated=out/'generated/quickjs-asm-generated.S.inc';text=generated.read_text()
pattern=r'    adr x16, (Lhc_invoke_C_(\w+))\n    bl Ljs_call_enter\n(Lhc_invoke_resume_\2:)'
def replace(m):return '    adr x7, '+m[1]+'\n    adr x0, Lhc_invoke_resume_'+m[2]+'\n    bl _qjs_bc_resume_native_frame_enter_call\n'+m[3]
if a.layout_control:
    # Unreachable padding matches direct-entry root size and all downstream
    # handler PCs, while preserving the original executed routing.
    control=r'(    adr x16, Lhc_invoke_C_(\w+)\n    bl Ljs_call_enter\nLhc_invoke_resume_\2:\n    b C_SYMBOL\([^\n]+\)\n)'
    text,count=re.subn(control,lambda m:m[1]+'    nop\n',text)
else:text,count=re.subn(pattern,replace,text)
assert count==8,count;generated.write_text(text)
run(['clang','-g','-I'+str(out/'generated'),'-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE','-c',root/'quickjs-asm-aarch64.S','-o',out/'quickjs-asm-aarch64.o'])
shutil.copy2(base/'libquickjs.a',out/'libquickjs.a');run(['ar','r',out/'libquickjs.a',out/'quickjs-asm-aarch64.o'])
cli=root.parent/'quickjs-llvm-handlers/.obj-handlerc-all-ir/stage1/tos'
run(['clang','-g','-rdynamic','-o',out/'qjs',cli/'qjs.o',cli/'repl.o',out/'libquickjs.a','-lm','-lpthread','-ldl'])
run(['clang','-O2','-Wall','-Wextra','-Wno-unused-parameter','-Werror','-I.',root/'tools/octane-bytecode.c',out/'libquickjs.a','-lm','-lpthread','-ldl','-o',out/'runner'])
# Relink the exact existing call-test object, preserving its internal counters.
proof=json.loads((base.parent/'proof.json').read_text());version=(root/'VERSION').read_text().strip()
flags=['-Werror=incompatible-pointer-types','-g','-O2','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="'+version+'"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE']
source=root/'tests/test_asm_js_calls.c';key=hashlib.sha256(json.dumps([digest(source),proof['C_source_sha256'],flags],sort_keys=True).encode()).hexdigest();test=root/'.obj-layered/test-cache'/('js_calls-tos-'+key+'.o');assert test.exists(),test
run(['clang','-g','-o',out/'js_calls',test,out/'libquickjs.a','-lm','-lpthread','-ldl'])
tests=[{'test':'native_calls','output':run([out/'js_calls'])}]
for name in ['frame_fallback','codegen','constructors','protocols']:
 tests.append({'test':name,'output':run([out/'qjs',root/('tests/test_asm_'+name+'.js')])})
record={'layout_control':a.layout_control,'experiment':'replace BL-to-stub/MOV/MOV/B by ADR/ADR/BL directly to the same native entry, preserving x0 continuation, x7 fallback and x30 return address','patched_sites':count,'production_source_commit':run(['git','rev-parse','HEAD']).strip(),'handler_object_unchanged':digest(out/'generated/handlers.o')==digest(base/'generated/handlers.o'),'input_library_sha256':digest(base/'libquickjs.a'),'generated_bridge_sha256':digest(generated),'root_object_sha256':digest(out/'quickjs-asm-aarch64.o'),'qjs_sha256':digest(out/'qjs'),'runner_sha256':digest(out/'runner'),'tests':tests}
(out/'proof.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record,indent=2))
