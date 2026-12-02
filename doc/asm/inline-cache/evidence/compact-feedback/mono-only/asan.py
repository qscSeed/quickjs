from pathlib import Path
import subprocess,json,hashlib,os
R=Path.cwd();O=R/'.obj-ic-compact';rows=[]
for mode in ['plain','tos']:
 flags=['-O1','-g','-Wall','-Werror','-fsanitize=address','-fno-omit-frame-pointer','-D__SANITIZE_ADDRESS__=1','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']
 if mode=='tos':flags+=['-DCONFIG_ASM_TOS_CACHE']
 for test in ['test_ic_compact','test_ic_prototypes','test_ic_transitions','test_ic_keyed']:
  binary=O/mode/(test+'_asan')
  subprocess.run(['clang',*flags,'tests/'+test+'.c',str(O/mode/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(binary)],check=True)
  for quarantine in [True,False]:
   env=dict(os.environ)
   if not quarantine:env['ASAN_OPTIONS']='quarantine_size_mb=0:thread_local_quarantine_size_kb=0'
   p=subprocess.run([str(binary)],capture_output=True,text=True,env=env)
   row=dict(mode=mode,test=test,default_quarantine=quarantine,command=[str(binary)],returncode=p.returncode,stdout=p.stdout,stderr=p.stderr,sha256=hashlib.sha256(binary.read_bytes()).hexdigest());rows.append(row);print(row,flush=True);(O/'asan-results.json').write_text(json.dumps(rows,indent=2)+'\n');assert p.returncode==0
