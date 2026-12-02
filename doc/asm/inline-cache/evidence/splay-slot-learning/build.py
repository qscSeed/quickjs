from pathlib import Path
import subprocess,shutil,json,hashlib
R=Path.cwd();O=R/'.obj-ic-slot-learning';S=O/'source'
def run(args):subprocess.run(list(map(str,args)),check=True)
run(['python3',O/'prepare.py'])
run(['clang','-O2','-g','-I.','-c',O/'fixed-driver.c','-o',O/'fixed-driver.o'])
rows=[]
for mode in ('plain','tos'):
 D=O/mode;D.mkdir(exist_ok=True)
 flags=['-O2','-g','-Wall','-Werror','-I'+str(S),'-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']
 if mode=='tos':flags+=['-DCONFIG_ASM_TOS_CACHE']
 run(['clang',*flags,'-c',S/'quickjs.c','-o',D/'quickjs.o'])
 shutil.copy2(R/'.obj-ic-decoder'/mode/'libquickjs.a',D/'libquickjs.a');run(['ar','r',D/'libquickjs.a',D/'quickjs.o'])
 run(['clang',O/'fixed-driver.o',D/'libquickjs.a','-lm','-lpthread','-ldl','-o',D/'fixed-octane'])
 rows.append({'mode':mode,'c_object_sha256':hashlib.sha256((D/'quickjs.o').read_bytes()).hexdigest(),'binary_sha256':hashlib.sha256((D/'fixed-octane').read_bytes()).hexdigest(),'handler_object_sha256':hashlib.sha256((R/'.obj-ic-decoder'/mode/'gen/handlers.o').read_bytes()).hexdigest()})
 print(mode,'BUILD PASS',flush=True)
(O/'build.json').write_text(json.dumps(rows,indent=2)+'\n')
