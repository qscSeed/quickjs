from pathlib import Path
import subprocess,json,hashlib
R=Path.cwd();O=R/'.obj-ic-vector-alloc';rows=[]
for mode in ['plain','tos']:
 flags=['-O1','-g','-Wall','-Werror','-fsanitize=address','-fno-omit-frame-pointer','-D__SANITIZE_ADDRESS__=1','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']
 if mode=='tos':flags+=['-DCONFIG_ASM_TOS_CACHE']
 binary=O/mode/'test_ic_bytecode_asan'
 subprocess.run(['clang',*flags,'tests/test_ic_bytecode.c',str(O/mode/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(binary)],check=True)
 p=subprocess.run([str(binary)],capture_output=True,text=True);row=dict(mode=mode,command=[str(binary)],returncode=p.returncode,stdout=p.stdout,stderr=p.stderr,sha256=hashlib.sha256(binary.read_bytes()).hexdigest());rows.append(row);print(row,flush=True);(O/'asan-results.json').write_text(json.dumps(rows,indent=2)+'\n');assert p.returncode==0
