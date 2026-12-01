from pathlib import Path
import subprocess,json,hashlib
R=Path.cwd();O=R/'.obj-ic-own-kind/retained';O.mkdir(exist_ok=True);rows=[]
for mode in ['plain','tos','c']:
 p=O/mode;p.mkdir(exist_ok=True)
 flags=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL']
 if mode!='c':flags+=['-DCONFIG_ASM_AARCH64']
 if mode=='tos':flags+=['-DCONFIG_ASM_TOS_CACHE']
 for test in ['test_ic_own_class',*(['test_ic_megamorphic'] if mode!='c' else [])]:
  command=['clang',*flags,'tests/'+test+'.c',str(R/'.obj-ic-prefix'/mode/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(p/test)]
  subprocess.run(command,check=True);run=subprocess.run([p/test],capture_output=True,text=True)
  row=dict(mode=mode,test=test,command=command,returncode=run.returncode,stdout=run.stdout,stderr=run.stderr,sha256=hashlib.sha256((p/test).read_bytes()).hexdigest());rows.append(row)
  print(row,flush=True);(O/'results.json').write_text(json.dumps(rows,indent=2)+'\n');assert run.returncode==0
