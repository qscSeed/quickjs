from pathlib import Path
import subprocess,shutil,re,json
root=Path('/Users/wangyimin/workspace/meituan/quickjs');r=root.parent/'quickjs-ic-bench/arm64-call-loops-20261109';s=(root/'quickjs-asm-calls.S.inc').read_text();checks=[]
for name in ['base','loop','zero','both']:
 text=s
 def replace(a,b):
  global text
  assert text.count(a)==1,(name,a);text=text.replace(a,b,1)
 if name in ['loop','both']:
  replace('Ljs_init_vars:\n    cbz w11, Ljs_vars_ready\n    stp xzr, x2, [x12], #16\n    sub w11, w11, #1\n    b Ljs_init_vars', '    cbz w11, Ljs_vars_ready\nLjs_init_vars:\n    stp xzr, x2, [x12], #16\n    subs w11, w11, #1\n    b.ne Ljs_init_vars')
  replace('Ljs_init_refs:\n    cbz w11, Ljs_refs_ready\n    str xzr, [x12], #8\n    sub w11, w11, #1\n    b Ljs_init_refs', '    cbz w11, Ljs_refs_ready\nLjs_init_refs:\n    str xzr, [x12], #8\n    subs w11, w11, #1\n    b.ne Ljs_init_refs')
  replace('    mov x2, #3\nLjs_fill_arg_loop:\n    cmp w0, w10\n    b.hs Ljs_args_ready\n    stp xzr, x2, [x12], #16\n    add w0, w0, #1\n    b Ljs_fill_arg_loop', '    mov x2, #3\n    subs w0, w10, w0\n    b.eq Ljs_args_ready\nLjs_fill_arg_loop:\n    stp xzr, x2, [x12], #16\n    subs w0, w0, #1\n    b.ne Ljs_fill_arg_loop')
 if name in ['zero','both']:
  replace('    nop // preserve the measured handler layout\n    ldr x9, [x19, #JS_ASM_STATE_B]', '    add x10, sp, #JS_ASM_CHILD_HEADER\n    ldr x9, [x19, #JS_ASM_STATE_B]')
  replace('    cbz w9, Ljs_release_locals', '    cbz w9, Ljs_clean_check')
 v=r/name;v.mkdir(exist_ok=True);(v/'calls.S.inc').write_text(text)
 entry=(root/'quickjs-asm-aarch64.S').read_text().replace('#include "quickjs-asm-calls.S.inc"',f'#include "{v}/calls.S.inc"');(v/'entry.S').write_text(entry)
 obj=v/'quickjs-asm-aarch64.o';subprocess.run(['clang','-g','-I'+str(root),'-DCONFIG_ASM_AARCH64','-c',str(v/'entry.S'),'-o',str(obj)],check=True)
 lib=v/'libquickjs.a';shutil.copy2(root/'libquickjs.a',lib);subprocess.run(['ar','rcs',str(lib),str(obj)],check=True)
 for source,output in [(str(root/'tools/octane-focus.c'),f'focus-{name}'),('/tmp/qjs-native-focus.c',f'native-focus-{name}'),(str(root/'tools/octane-bytecode.c'),f'octane-{name}')]:
  subprocess.run(['clang','-O2','-g',source,str(lib),'-lm','-lpthread','-ldl','-o',str(r/'bin'/output)],check=True)
 with (v/'validation.log').open('w') as f:
  for test in ['test_asm_js_calls','test_asm_raw','test_asm_refcount','test_asm_interrupt']:
   subprocess.run(['clang','-g',str(root/'.obj-arm64/tests'/(test+'.o')),str(lib),'-lm','-lpthread','-ldl','-o',str(v/test)],check=True)
   p=subprocess.run([str(v/test)],capture_output=True,text=True,timeout=90);f.write(p.stdout+p.stderr);assert p.returncode==0,(name,test,p.stderr);checks.append([name,test,p.returncode,p.stdout])
 # Linked addresses must match, not just source lengths.
 symbols=subprocess.check_output(['nm','-n',str(r/f'bin/octane-{name}')],text=True);(v/'symbols.txt').write_text(symbols)
 if name=='base':base_symbols=symbols
 else:assert symbols==base_symbols,'layout changed'
(r/'validation.json').write_text(json.dumps(checks,indent=2)+'\n');print('Four layout-matched controls passed all four directed suites',flush=True)
