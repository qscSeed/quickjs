from pathlib import Path
import subprocess,os,json,hashlib
R=Path.cwd();O=R/'.obj-ic-primary-publication';rows=[]
for mode in ('plain','tos'):
 f=['-O1','-g','-Wall','-Werror','-fsanitize=address','-fno-omit-frame-pointer','-D__SANITIZE_ADDRESS__=1','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']+(['-DCONFIG_ASM_TOS_CACHE'] if mode=='tos' else [])
 for test in ('test_ic_feedback','test_ic_prototypes','test_ic_transitions'):
  exe=O/mode/(test+'_asan');subprocess.run(['clang',*f,'tests/'+test+'.c',str(O/mode/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(exe)],check=True)
  for zero in (False,True):
   env=dict(os.environ)
   if zero:env['ASAN_OPTIONS']='quarantine_size_mb=0:thread_local_quarantine_size_kb=0'
   p=subprocess.run([str(exe)],capture_output=True,text=True,env=env);rows.append(dict(mode=mode,test=test,zero_quarantine=zero,returncode=p.returncode,stdout=p.stdout,stderr=p.stderr,binary_sha256=hashlib.sha256(exe.read_bytes()).hexdigest()));(O/'asan-results.json').write_text(json.dumps(rows,indent=2)+'\n');assert p.returncode==0,p.stdout+p.stderr
   print(mode,test,'zero' if zero else 'default','PASS',flush=True)
