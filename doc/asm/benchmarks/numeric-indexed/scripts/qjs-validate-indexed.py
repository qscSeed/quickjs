from pathlib import Path
import subprocess,os,json,concurrent.futures,shutil
root=Path('/Users/wangyimin/workspace/meituan/quickjs');d=root.parent/'quickjs-ic-bench/arm64-numeric-paths-20261109/indexed';d.mkdir(exist_ok=True);v=d/'sanitize';v.mkdir()
flags=['-O2','-g','-funsigned-char','-fwrapv','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE','-fsanitize=address,undefined','-fno-omit-frame-pointer']
tests=['test_asm_js_calls','test_asm_raw','test_asm_refcount','test_asm_interrupt']
compile_jobs=[('quickjs.c',v/'quickjs.o')]+[(f'tests/{t}.c',v/(t+'.o')) for t in tests]
def compile(job):
 src,obj=job;subprocess.run(['clang',*flags,'-c',src,'-o',str(obj)],cwd=root,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(compile,compile_jobs))
objects=[]
for member in subprocess.check_output(['ar','t',str(root/'libquickjs.a')],text=True).splitlines():
 if member.startswith('__.SYMDEF'):continue
 name=Path(member).name
 if name=='quickjs.o':objects.append(str(v/name));continue
 if name=='quickjs-asm-aarch64.o':objects.append(str(root/'.obj-arm64'/name));continue
 matches=list((root/'.obj-arm64-sanitize').rglob(name));assert len(matches)==1,(name,matches);objects.append(str(matches[0]))
lib=v/'libquickjs.a';subprocess.run(['ar','rcs',str(lib),*objects],check=True)
link=['-g','-fsanitize=address,undefined','-fno-omit-frame-pointer']
subprocess.run(['clang',*link,str(root/'.obj-arm64-sanitize/qjs.o'),str(root/'.obj-arm64-sanitize/repl.o'),str(lib),'-lm','-lpthread','-ldl','-o',str(v/'qjs')],check=True)
for test in tests:subprocess.run(['clang',*link,str(v/(test+'.o')),str(lib),'-lm','-lpthread','-ldl','-o',str(v/test)],check=True)
args=[['tests/test_closure.js'],['tests/test_language.js'],['--std','tests/test_builtin.js'],['tests/test_loop.js'],['tests/test_bigint.js'],['tests/test_cyclic_import.js'],['tests/test_worker.js'],['tests/test_std.js'],['tests/test_rw_handler.js'],['--experimental','tests/test_intl.js'],['tests/test_asm_compare.js'],['tests/test_asm_bindings.js'],['tests/test_asm_fast_paths.js'],['tests/test_asm_tos.js'],['tests/test_asm_cached_properties.js'],['tests/test_asm_numeric_paths.js'],['tests/test_asm_constructors.js'],['tests/test_asm_indexed_paths.js']]
checks=[]
for mode,exe,internals in [('release',root/'qjs',[root/'.obj-arm64'/t for t in tests]),('sanitize',v/'qjs',[v/t for t in tests])]:
 with (d/(mode+'-validation.log')).open('w') as log:
  for cmd in [[str(exe),*a] for a in args]+[[str(p)] for p in internals]:
   p=subprocess.run(cmd,cwd=root,capture_output=True,text=True,env={**os.environ,'TZ':'UTC','ASAN_OPTIONS':'detect_leaks=0:halt_on_error=1','UBSAN_OPTIONS':'halt_on_error=1:print_stacktrace=1'},timeout=120)
   log.write(repr(cmd)+'\n'+p.stdout+p.stderr);log.flush();checks.append({'mode':mode,'command':cmd,'returncode':p.returncode});assert p.returncode==0,(cmd,p.stdout,p.stderr)
(d/'validation.json').write_text(json.dumps({'scope':'ASan+UBSan C core and aux; assembly memory uninstrumented; leak detection off','checks':checks},indent=2)+'\n')
print('22 release suites and 22 C-core ASan+UBSan suites passed',flush=True)
