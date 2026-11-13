import subprocess,json
from pathlib import Path
out=Path('.obj-mainline-port-20261114');version=Path('VERSION').read_text().strip();flags=['-O2','-g','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="'+version+'"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64'];records=[]
def run(cmd):
 r=subprocess.run(cmd,capture_output=True,text=True);records.append({'command':cmd,'returncode':r.returncode,'stdout':r.stdout,'stderr':r.stderr});(out/'gc-checks.json').write_text(json.dumps(records,indent=2)+'\n');assert not r.returncode,r.stderr;print(r.stdout.strip(),flush=True)
for mode in ['plain','tos']:
 f=flags+(['-DCONFIG_ASM_TOS_CACHE'] if mode=='tos' else [])
 for option in [0,1]:run(['clang',*f,'-DQJS_ASM_GC_CHILDREN='+str(option),str(out/'gc/measure.c'),str(out/mode/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(out/'gc'/f'{mode}-{option}')])
 run(['clang',*f,'tests/test_gc_traversal.c',str(out/mode/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(out/mode/'gc-traversal')]);run([str(out/mode/'gc-traversal')])
run(['clang',*flags,'-O1','-fsanitize=address,undefined','-fno-omit-frame-pointer','tests/test_gc_traversal.c',str(out/'plain/libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(out/'gc/oracle-sanitized')])
import os
os.environ['ASAN_OPTIONS']='detect_leaks=0';run([str(out/'gc/oracle-sanitized')])
