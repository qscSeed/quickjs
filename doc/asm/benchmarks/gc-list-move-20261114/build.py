import hashlib,json,os,subprocess
from pathlib import Path
root=Path.cwd();out=root/'.obj-gc-move-20261114';records=[]
flags=['-O2','-g','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="'+(root/'VERSION').read_text().strip()+'"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64','-I'+str(root)]
def run(label,cmd):
 r=subprocess.run(list(map(str,cmd)),capture_output=True,text=True,env={**os.environ,'ASAN_OPTIONS':'detect_leaks=0'})
 records.append({'label':label,'command':list(map(str,cmd)),'returncode':r.returncode,'stdout':r.stdout,'stderr':r.stderr});(out/'checks.json').write_text(json.dumps(records,indent=2)+'\n')
 if r.returncode:raise RuntimeError(label+'\n'+r.stdout+r.stderr)
 print(label,r.stdout.strip()[-150:],flush=True)
assert hashlib.sha256((out/'quickjs-before.c').read_bytes()).hexdigest()==hashlib.sha256((root/'quickjs.c').read_bytes()).hexdigest()
for mode in ('plain','tos'):
 f=flags+(['-DCONFIG_ASM_TOS_CACHE'] if mode=='tos' else []);lib=root/'.obj-mainline-fusion-20261114/verified'/mode/'libquickjs.a'
 for variant,source in [('before','quickjs-before.c'),('candidate','quickjs-candidate.c')]:
  f=flags+(['-DCONFIG_ASM_TOS_CACHE'] if mode=='tos' else [])+(['-DCONFIG_GC_MOVE_TEST'] if variant=='candidate' else [])
  define='-DQJS_GC_SOURCE="'+str(out/source)+'"'
  for fixture in ['ordinary-traversal','measure']:
   binary=out/(mode+'-'+variant+'-'+fixture)
   run(mode+'-'+variant+'-build-'+fixture,['clang',*f,define,out/(fixture+'.c'),lib,'-lm','-lpthread','-ldl','-o',binary])
   if fixture=='ordinary-traversal':run(mode+'-'+variant+'-oracle',[binary])
  if variant=='candidate':
   binary=out/(mode+'-san')
   run(mode+'-san-build',['clang',*f,'-O1','-fsanitize=address,undefined','-fno-omit-frame-pointer',define,out/'ordinary-traversal.c',lib,'-lm','-lpthread','-ldl','-o',binary]);run(mode+'-san',[binary])
print('ALL_COMPLETE',flush=True)
