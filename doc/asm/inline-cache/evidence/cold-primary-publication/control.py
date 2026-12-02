from pathlib import Path
import shutil,subprocess,sys,json,hashlib
R=Path.cwd();O=R/'.obj-ic-primary-publication';S=O/'parent-source';S.mkdir(exist_ok=True)
for p in R.iterdir():
 if p.is_file() and p.suffix in ('.c','.h','.inc'):shutil.copy2(p,S/p.name)
(S/'quickjs-ic-runtime.inc').write_bytes(subprocess.check_output(['git','show','c5fada5:quickjs-ic-runtime.inc']))
sys.path.insert(0,str(R/'tools/asmgen'));from objectfile import ObjectFile
rows=[]
for mode in ('plain','tos'):
 D=O/'control'/mode;D.mkdir(parents=True,exist_ok=True)
 flags=['-O2','-g','-Wall','-Werror','-I'+str(S),'-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']+(['-DCONFIG_ASM_TOS_CACHE'] if mode=='tos' else [])
 subprocess.run(['clang',*flags,'-c',str(S/'quickjs.c'),'-o',str(D/'quickjs.o')],check=True)
 parts=[]
 for p in (D/'quickjs.o',R/'.obj-ic-decoder'/mode/'quickjs.o'):
  obj=ObjectFile(p.read_bytes());s=obj.section('__text','.text');parts.append(bytes(obj.data[s.offset:s.offset+s.size]))
 equal=parts[0]==parts[1];row=dict(mode=mode,rebuilt_control_vs_frozen_parent_text_identical=equal,rebuilt_text_sha256=hashlib.sha256(parts[0]).hexdigest(),frozen_text_sha256=hashlib.sha256(parts[1]).hexdigest());rows.append(row);print(row,flush=True)
(O/'control.json').write_text(json.dumps(rows,indent=2)+'\n')
assert all(r['rebuilt_control_vs_frozen_parent_text_identical'] for r in rows)
