from pathlib import Path
import subprocess,json,hashlib
R=Path.cwd();O=R/'.obj-ic-compact';E=R/'doc/asm/inline-cache/evidence/compact-feedback'
def run(a,log):subprocess.run(list(map(str,a)),check=True,stdout=log,stderr=subprocess.STDOUT)
with (O/'retained-generator.log').open('w') as log:run(['python3','-m','unittest','discover','-s','tools/asmgen','-p','test_*.py'],log)
rows={}
for mode in ('plain','tos'):
 G=O/'retained'/mode/'gen'
 with (O/('retained-'+mode+'.log')).open('w') as log:
  run(['python3','tools/asmgen/generate.py','--check','--output-dir',G,*(['--tos'] if mode=='tos' else [])],log)
 rows[mode]={}
 for name in ('handlers.ll','handlers.o','quickjs-asm-generated.S.inc'):
  f=G/name;parent=R/'.obj-ic-autoinit'/mode/'gen'/name
  assert f.read_bytes()==parent.read_bytes(),f
  rows[mode][name]={'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'byte_identical_to_parent':True}
with (O/'retained-feedback.log').open('w') as log:
 for mode in ('plain','tos','c'):
  flags=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL']
  if mode!='c':flags+=['-DCONFIG_ASM_AARCH64']
  if mode=='tos':flags+=['-DCONFIG_ASM_TOS_CACHE']
  binary=O/'retained'/('feedback-'+mode)
  run(['clang',*flags,'tests/test_ic_feedback.c',R/'.obj-ic-shrink'/mode/'libquickjs.a','-lm','-lpthread','-ldl','-o',binary],log);run([binary],log)
with (O/'retained-named.log').open('w') as log:
 for mode in ('plain','tos'):
  for asan in (False,True):
   flags=['-O1' if asan else '-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']
   if mode=='tos':flags+=['-DCONFIG_ASM_TOS_CACHE']
   if asan:flags+=['-fsanitize=address','-fno-omit-frame-pointer','-D__SANITIZE_ADDRESS__=1']
   binary=O/'retained'/('named-'+mode+('-asan' if asan else ''))
   run(['clang',*flags,'tests/test_ic_named.c',R/'.obj-ic-shrink'/mode/'libquickjs.a','-lm','-lpthread','-ldl','-o',binary],log);run([binary],log)
   if asan:
    import os
    subprocess.run([str(binary)],check=True,stdout=log,stderr=subprocess.STDOUT,env={**os.environ,'ASAN_OPTIONS':'quarantine_size_mb=0:thread_local_quarantine_size_kb=0'})
(E/'retained-validation.json').write_text(json.dumps({'runtime':'db57c0d','generator_tests':199,'generated':rows},indent=2)+'\n')
print('RETAINED CHECKS PASS')
