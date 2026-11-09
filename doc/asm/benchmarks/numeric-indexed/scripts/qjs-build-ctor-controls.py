from pathlib import Path
import subprocess,shutil,json,hashlib
root=Path('/Users/wangyimin/workspace/meituan/quickjs');r=root.parent/'quickjs-ic-bench/arm64-numeric-paths-20261109';d=r/'constructors';d.mkdir();(d/'bin').mkdir();(d/'source').mkdir()
files=list(root.glob('quickjs*.[ch]'))+list(root.glob('quickjs*.inc'))+list(root.glob('quickjs*.S'))+[root/'Makefile',root/'tests/test_asm_js_calls.c',root/'tests/test_asm_constructors.js']
manifest={}
for p in files:
 rel=p.relative_to(root);dst=d/'source'/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst);manifest[str(rel)]=hashlib.sha256(p.read_bytes()).hexdigest()
(d/'source-sha256.json').write_text(json.dumps(manifest,indent=2)+'\n')
symbols=None
for name in ['off','on']:
 v=d/name;v.mkdir();s=(root/'quickjs-asm-control.S.inc').read_text()
 if name=='off':
  a=s.index('Lcontrol_call_constructor:');i=s.index('    cmn x2, #1',a);s=s[:i]+s[i:].replace('    cmn x2, #1','    b Lconstructor_generic',1)
 (v/'control.S.inc').write_text(s)
 entry=(root/'quickjs-asm-aarch64.S').read_text().replace('#include "quickjs-asm-control.S.inc"',f'#include "{v}/control.S.inc"')
 (v/'entry.S').write_text(entry);obj=v/'quickjs-asm-aarch64.o'
 subprocess.run(['clang','-g','-I'+str(root),'-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE','-c',str(v/'entry.S'),'-o',str(obj)],check=True)
 lib=v/'libquickjs.a';shutil.copy2(root/'libquickjs.a',lib);subprocess.run(['ar','rcs',str(lib),str(obj)],check=True)
 for source,label in [(root/'tools/octane-suite.c','suite'),(root/'tools/octane-bytecode.c','octane'),(r.parent/'arm64-cached-fields-20261109/property-focus.c','focus')]:
  subprocess.run(['clang','-O2','-g',str(source),str(lib),'-lm','-lpthread','-ldl','-o',str(d/f'bin/{label}-{name}')],check=True)
 sym=subprocess.check_output(['nm','-n',str(d/f'bin/octane-{name}')],text=True);(v/'symbols.txt').write_text(sym)
 if symbols is None:symbols=sym
 else:assert sym==symbols,'symbol positions differ'
for name in ['c','before','previous']:
 for label in ['suite','focus']:
  shutil.copy2(r/f'bin/{label}-{name}',d/f'bin/{label}-{name}')
print('Constructor on/off controls linked: same C core and symbol addresses')
