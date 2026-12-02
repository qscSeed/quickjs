from pathlib import Path
import subprocess,os,json
R=Path.cwd();O=R/'.obj-ic-shrink'
def run(a,log):
 subprocess.run(list(map(str,a)),check=True,stdout=log,stderr=subprocess.STDOUT)
for mode in ['plain','tos','c']:
 with (O/('checks-'+mode+'.log')).open('w') as log:
  run(['python3',O/'regression.py',mode,'test_bc_shrink','test_ic_bytecode'],log)
 print('DIRECTED PASS',mode,flush=True)
with (O/'asan.log').open('w') as log:
 for name in ['test_bc_shrink','test_ic_bytecode']:
  flags=['-O1','-g','-Wall','-Werror','-fsanitize=address','-fno-omit-frame-pointer','-D__SANITIZE_ADDRESS__=1','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL']
  binary=O/'c'/(name+'-asan')
  run(['clang',*flags,'tests/'+name+'.c',O/'c/libquickjs.a','-lm','-lpthread','-ldl','-o',binary],log)
  run([binary],log)
  subprocess.run([str(binary)],check=True,stdout=log,stderr=subprocess.STDOUT,env={**os.environ,'ASAN_OPTIONS':'quarantine_size_mb=0:thread_local_quarantine_size_kb=0'})
 print('ASAN PASS',flush=True)
with (O/'test262-run.log').open('w') as log:run(['python3',O/'validate.py'],log)
print('FULL TEST262 PASS',flush=True)
with (O/'diagnose.log').open('w') as log:run(['caffeinate','-d','-i','-s','python3',O/'diagnose.py'],log)
print('DIAGNOSTICS PASS',flush=True)
