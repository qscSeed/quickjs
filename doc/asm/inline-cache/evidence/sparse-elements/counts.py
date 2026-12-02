from pathlib import Path
import subprocess,json,hashlib
R=Path.cwd();O=R/'.obj-sparse';B=R.parent/'quickjs-llvm-ic-keyed-bridge/.obj-keyed-bridge';P=R.parent/'quickjs-llvm-ic';M=R.parent/'quickjs-llvm-ic-metadata/.obj-ic-metadata/plain/bytecode';rows=[]
for mode in ['plain','tos']:
 D=O/mode;flags=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']+(['-DCONFIG_ASM_TOS_CACHE'] if mode=='tos' else [])
 subprocess.run(['clang',*flags,'-c',str(O/'bridge-counts.c'),'-o',str(D/'counts.o')],check=True)
 for name,lib in [('parent',B/mode/'libquickjs.a'),('current',D/'libquickjs.a')]:
  exe=D/('count-'+name);subprocess.run(['clang',str(P/'.obj-ic-shape-work/fixed-driver.o'),str(D/'counts.o'),str(lib),'-lm','-lpthread','-ldl','-o',str(exe)],check=True)
  for suite in ['Crypto','Typescript','Splay','CodeLoad']:
   cmd=[str(exe),'--run',str(M),'--suite',suite];p=subprocess.run(cmd,capture_output=True,text=True,timeout=180);(D/('counts-'+name+'-'+suite+'.log')).write_text(p.stdout+p.stderr);assert p.returncode==0 and 'bytecode_files_loaded=21 source_files_loaded=0' in p.stderr,p.stdout+p.stderr
   counts=[json.loads(l[7:]) for l in p.stderr.splitlines() if l.startswith('COUNTS ')];assert len(counts)==1
   row=dict(mode=mode,variant=name,suite=suite,counts=counts[0],command=cmd,binary_sha256=hashlib.sha256(exe.read_bytes()).hexdigest());rows.append(row);(O/'counts.json').write_text(json.dumps(rows,indent=2)+'\n');print(row,flush=True)
