from pathlib import Path
import subprocess,shutil,json,os
root=Path('/Users/wangyimin/workspace/meituan/quickjs');r=root.parent/'quickjs-ic-bench/arm64-gap-validation-20261108';src=r/'source';v=r/'sanitize';v.mkdir(exist_ok=True)
p=src/'quickjs.c';s=p.read_text();s=s.replace('        state.byte_code=(const uint8_t *)1; state.var_buf=(JSValue *)3;\n        state.arg_buf=(JSValue *)5; state.cpool=(JSValue *)7;\n        state.byte_code_len=UINT64_MAX; state.interrupt_counter=(int *)9;\n','');assert 'JSAsmState state;\n' in s
s=s.replace('        JSAsmState state;\n','''        JSAsmState state;
        state.byte_code=(const uint8_t *)1; state.var_buf=(JSValue *)3;
        state.arg_buf=(JSValue *)5; state.cpool=(JSValue *)7;
        state.byte_code_len=UINT64_MAX; state.interrupt_counter=(int *)9;
''',1);p.write_text(s)
flags=['-O2','-g','-funsigned-char','-fwrapv','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64','-fsanitize=address,undefined','-fno-omit-frame-pointer']
subprocess.run(['clang',*flags,'-c',str(p),'-o',str(v/'quickjs.o')],check=True)
# Use already instrumented auxiliary objects from the validated root sanitizer build.
members=subprocess.check_output(['ar','t',str(r/'both/libquickjs.a')],text=True).splitlines();objects=[]
for member in members:
 if member.startswith('__.SYMDEF'):continue
 name=Path(member).name
 if name=='quickjs.o':objects.append(str(v/name));continue
 if name=='quickjs-asm-aarch64.o':objects.append(str(r/'both'/name));continue
 matches=list((root/'.obj-arm64-sanitize').rglob(name));assert len(matches)==1,(name,matches);objects.append(str(matches[0]))
lib=v/'libquickjs.a';subprocess.run(['ar','rcs',str(lib),*objects],check=True)
link=['-fsanitize=address,undefined','-fno-omit-frame-pointer','-g']
subprocess.run(['clang',*link,str(root/'.obj-arm64-sanitize/qjs.o'),str(root/'.obj-arm64-sanitize/repl.o'),str(lib),'-lm','-lpthread','-ldl','-o',str(v/'qjs')],check=True)
for test in ['test_asm_raw','test_asm_refcount']:
 obj=v/(test+'.o');subprocess.run(['clang',*flags,'-c',str(src/f'tests/{test}.c'),'-o',str(obj)],check=True)
 subprocess.run(['clang',*link,str(obj),str(lib),'-lm','-lpthread','-ldl','-o',str(v/test)],check=True)
commands=[[str(v/'qjs'),*args] for args in [['tests/test_closure.js'],['tests/test_language.js'],['--std','tests/test_builtin.js'],['tests/test_loop.js'],['tests/test_bigint.js'],['tests/test_cyclic_import.js'],['tests/test_worker.js'],['tests/test_std.js'],['tests/test_rw_handler.js'],['--experimental','tests/test_intl.js'],['tests/test_asm_compare.js'],['tests/test_asm_bindings.js'],['tests/test_asm_fast_paths.js'],['tests/test_asm_tos.js']]]
commands += [[str(v/t)] for t in ['test_asm_raw','test_asm_refcount']]
checks=[]
with (r/'sanitizer.log').open('w') as log:
 for cmd in commands:
  p=subprocess.run(cmd,cwd=root,capture_output=True,text=True,env={**os.environ,'TZ':'UTC','ASAN_OPTIONS':'detect_leaks=0:halt_on_error=1','UBSAN_OPTIONS':'halt_on_error=1:print_stacktrace=1'},timeout=90)
  log.write(repr(cmd)+'\n'+p.stdout+p.stderr);log.flush();checks.append(dict(command=cmd,returncode=p.returncode));assert p.returncode==0,(cmd,p.stderr)
(r/'sanitizer.json').write_text(json.dumps({'omitted_fields':'invalid pointer / UINT64_MAX poison','core_and_aux':'ASan+UBSan; handwritten assembly memory not instrumented','checks':checks},indent=2)+'\n')
print('poisoned omitted fields and ASan+UBSan checks passed',flush=True)
