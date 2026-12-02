from pathlib import Path
import subprocess,sys,shutil,json
R=Path.cwd();O=R/'.obj-feedback';O.mkdir(exist_ok=True);sys.path.insert(0,'tools/asmgen')
from backend import Function
from ir import FEEDBACK,FEEDBACK_SLOT
original=Function.instruction;seen=[]
def instruction(f,i):
 original(f,i)
 if i.op=='address' and i.result.type==FEEDBACK_SLOT and i.args[0].type==FEEDBACK:
  assert f.p.spec.name in ['get_field','get_field2','get_length','put_field','get_array_el','get_array_el2','get_array_el3','put_array_el']
  ptr=f.gep(f.v(i.args[0]),f.m.c['JS_ASM_FEEDBACK_SLOTS']+f.m.c['JS_ASM_IC_SLOT_SIZE']-8)
  old=f.assign(f.temp(),f'load volatile i64, ptr {ptr}, align 8');new=f.assign(f.temp(),f'add i64 {old}, 1');f.out(f'store volatile i64 {new}, ptr {ptr}, align 8')
  seen.append(dict(function=f.name,feedback_value=i.args[0].id,slot_value=i.result.id,offset=f.m.c['JS_ASM_FEEDBACK_SLOTS']+f.m.c['JS_ASM_IC_SLOT_SIZE']-8))
Function.instruction=instruction
from compiler import compile_handlers
from operations import operations
from generate import CONTRACT
result=compile_handlers('clang',O/'gen',operations(),CONTRACT,target=subprocess.check_output(['clang','-dumpmachine'],text=True).strip(),cached=True)
(O/'instrumented-sites.json').write_text(json.dumps(seen,indent=2)+'\n');assert len(seen)==12,len(seen)
B=R.parent/'quickjs-llvm-ic-sparse/.obj-sparse/tos/libquickjs.a';lib=O/'libquickjs.a';shutil.copy2(B,lib)
flags=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE']
def run(cmd):print('RUN',*map(str,cmd),flush=True);subprocess.run(list(map(str,cmd)),check=True)
run(['clang',*flags,'-c',O/'diagnostic-main.c','-o',O/'quickjs.o']);run(['ar','r',lib,O/'quickjs.o',O/'gen/handlers.o'])
run(['clang',*flags,O/'calibrate.c',lib,'-lm','-lpthread','-ldl','-o',O/'calibrate'])
run(['clang',R.parent/'quickjs-llvm-ic/.obj-ic-shape-work/fixed-driver.o',lib,'-lm','-lpthread','-ldl','-o',O/'fixed'])
print('DIAGNOSTIC BUILD PASS; original IR and native/root audits retained; no timing image',flush=True)
