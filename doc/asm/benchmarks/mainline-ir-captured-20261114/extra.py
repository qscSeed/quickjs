import json,os,subprocess
from pathlib import Path
out=Path('.obj-mainline-fusion-20261114');version=Path('VERSION').read_text().strip();records=[];flags=['-O2','-g','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="'+version+'"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']
def run(name,cmd):
 r=subprocess.run(list(map(str,cmd)),capture_output=True,text=True);records.append({'name':name,'command':list(map(str,cmd)),'returncode':r.returncode,'stdout':r.stdout,'stderr':r.stderr});(out/'extra-checks.json').write_text(json.dumps(records,indent=2)+'\n');assert not r.returncode,r.stderr;print(name,r.stdout.strip()[-120:],flush=True)
for mode in ['plain','tos']:
 f=flags+(['-DCONFIG_ASM_TOS_CACHE'] if mode=='tos' else []);new=out/'verified'/mode/'libquickjs.a';old=Path('.obj-mainline-repair-20261114/extended')/mode/'libquickjs.a'
 run(mode+'-old-build',['clang',*f,'tests/test_asm_captured_poll.c',old,'-lm','-lpthread','-ldl','-o',out/(mode+'-old-poll')]);run(mode+'-old',[out/(mode+'-old-poll')])
 run(mode+'-release-build',['clang',*f,'tests/test_asm_captured_poll.c',new,'-lm','-lpthread','-ldl','-o',out/(mode+'-release-poll')]);run(mode+'-release',[out/(mode+'-release-poll')])
 run(mode+'-san-build',['clang',*f,'-O1','-fsanitize=address,undefined','-fno-omit-frame-pointer','tests/test_asm_captured_poll.c',new,'-lm','-lpthread','-ldl','-o',out/(mode+'-san-probe')]);os.environ['ASAN_OPTIONS']='detect_leaks=0';run(mode+'-san',[out/(mode+'-san-probe')])
