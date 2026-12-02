from pathlib import Path
import subprocess,json,os
R=Path.cwd();O=R/'.obj-ic-metadata';rows=[]
for mode in ('plain','tos','c'):
 base=['-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL']+(['-DCONFIG_ASM_AARCH64'] if mode!='c' else [])+(['-DCONFIG_ASM_TOS_CACHE'] if mode=='tos' else [])
 for sanitizer in (False,True):
  extra=['-O1','-fsanitize=address','-fno-omit-frame-pointer','-D__SANITIZE_ADDRESS__=1'] if sanitizer else ['-O2'];exe=O/mode/('test_ic_metadata_final'+('_asan' if sanitizer else ''))
  subprocess.run(['clang',*base,*extra,'tests/test_ic_metadata.c',str(O/mode/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(exe)],check=True)
  for zero in ((False,True) if sanitizer else (False,)):
   env=dict(os.environ)
   if zero:env['ASAN_OPTIONS']='quarantine_size_mb=0:thread_local_quarantine_size_kb=0'
   p=subprocess.run([str(exe)],capture_output=True,text=True,env=env);rows.append(dict(mode=mode,asan=sanitizer,zero=zero,returncode=p.returncode,stdout=p.stdout,stderr=p.stderr));(O/'metadata-final-results.json').write_text(json.dumps(rows,indent=2)+'\n');assert p.returncode==0,p.stdout+p.stderr
   print(mode,sanitizer,zero,p.stdout.strip(),'PASS',flush=True)
