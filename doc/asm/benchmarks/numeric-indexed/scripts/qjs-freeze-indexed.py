from pathlib import Path
import subprocess,shutil,json,hashlib
root=Path('/Users/wangyimin/workspace/meituan/quickjs');d=root.parent/'quickjs-ic-bench/arm64-numeric-paths-20261109/indexed';(d/'source').mkdir();(d/'bin').mkdir()
manifest={}
for p in list(root.glob('quickjs*.[ch]'))+list(root.glob('quickjs*.inc'))+list(root.glob('quickjs*.S'))+[root/'Makefile',root/'tests/test_asm_raw.c',root/'tests/test_asm_js_calls.c',root/'tests/test_asm_constructors.js',root/'tests/test_asm_numeric_paths.js',root/'tests/test_asm_indexed_paths.js',root/'tools/octane-suite.c']:
 rel=p.relative_to(root);dst=d/'source'/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst);manifest[str(rel)]=hashlib.sha256(p.read_bytes()).hexdigest()
(d/'source-sha256.json').write_text(json.dumps(manifest,indent=2)+'\n');shutil.copy2(root/'libquickjs.a',d/'libquickjs.a');shutil.copy2(root/'qjs',d/'qjs')
for label,lib in [('asm',d/'libquickjs.a'),('before',d.parent.parent/'arm64-gap-validation-20261108/base/libquickjs.a')]:
 subprocess.run(['clang','-O2','-g',str(root/'tools/octane-bytecode.c'),str(lib),'-lm','-lpthread','-ldl','-o',str(d/f'bin/octane-{label}')],check=True)
shutil.copy2(root.parent/'quickjs-ic-bench/arm64-original-bytecode-20261108/bin/octane-c',d/'bin/octane-c')
for cache in [False,True]:
 obj=d/('elf-cache.o' if cache else 'elf-plain.o');cmd=['clang','-target','aarch64-linux-gnu','-I'+str(root),'-DCONFIG_ASM_AARCH64']+(['-DCONFIG_ASM_TOS_CACHE'] if cache else [])+['-c',str(root/'quickjs-asm-aarch64.S'),'-o',str(obj)];subprocess.run(cmd,check=True)
p=subprocess.run(['python3','tools/asm-coverage.py','--object','.obj-arm64/quickjs-asm-aarch64.o','--native-object','.obj-arm64/quickjs.o','--objdump',subprocess.check_output(['xcrun','--find','llvm-objdump'],text=True).strip(),'--json'],capture_output=True,text=True,cwd=root);(d/'object-validation.json').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
print('Frozen cached candidate, both comparison baselines, ELF plain/cache compilation and native 250-handler validation')
