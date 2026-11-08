from pathlib import Path
import subprocess,shutil,json,re,hashlib
root=Path('/Users/wangyimin/workspace/meituan/quickjs');r=root.parent/'quickjs-ic-bench/arm64-call-path-audit-20261108';old=root.parent/'quickjs-ic-bench/arm64-ras-js-calls-20261108';v=r/'restore';v.mkdir(exist_ok=True)
calls=(root/'quickjs-asm-calls.S.inc').read_text();i=calls.index('Ljs_locals_done:');oldblock=calls[i:]
new='''Ljs_locals_done:
    // Child state and inline JSStackFrame have fixed offsets from native SP.
    // Reuse the already loaded parent frame and saved caller context.
    ldr x9, [sp, #JS_ASM_CHILD_SF]
#ifdef JS_ASM_TOS_CACHE
    ldr x10, [x28, #JS_ASM_CTX_RT]
#else
    mov x10, x24
#endif
    str x9, [x10, #JS_ASM_RT_CURRENT_FRAME]
    ldp x0, x1, [sp, #JS_ASM_RESULT]
    ldr x28, [sp, #48]
    ldr x19, [sp, #JS_ASM_PARENT]
    ldp x26, x25, [x9, #24]
    ldp x20, x21, [x19, #JS_ASM_PC]
    ldr x9, [x19, #JS_ASM_STATE_B]
    ldr x27, [x9, #JS_ASM_B_CPOOL]
    ldr x16, [sp, #JS_ASM_CHILD_SAVED_SP]
    ldr x17, [sp, #JS_ASM_CHILD_CONTINUE]
    mov sp, x16
    ret x17
    // Preserve all following instruction addresses for the counterfactual.
    nop
    nop
'''
(v/'calls.S.inc').write_text(calls[:i]+new)
entry=(root/'quickjs-asm-aarch64.S').read_text().replace('#include "quickjs-asm-calls.S.inc"',f'#include "{v}/calls.S.inc"');(v/'entry.S').write_text(entry)
obj=v/'quickjs-asm-aarch64.o';subprocess.run(['clang','-g','-I'+str(root),'-DCONFIG_ASM_AARCH64','-c',str(v/'entry.S'),'-o',str(obj)],check=True)
def words(obj):
 s=subprocess.check_output(['/Library/Developer/CommandLineTools/usr/bin/llvm-objdump','-s','--section=__text',str(obj)],text=True)
 return [w for l in s.splitlines() if re.match(r'^\s*[0-9a-f]{4,} ',l) for w in l.split()[1:5]]
a=words(root/'.obj-arm64/quickjs-asm-aarch64.o');b=words(obj);assert len(a)==len(b),(len(a),len(b));diff=[i for i,(x,y) in enumerate(zip(a,b)) if x!=y]
assert diff and max(diff)-min(diff)<16 and len(diff)<=16,diff
lib=v/'libquickjs.a';shutil.copy2(old/'bin/libquickjs-ras.a',lib);subprocess.run(['ar','rcs',str(lib),str(obj)],check=True)
subprocess.run(['clang','-O2','-g',str(root/'tools/octane-focus.c'),str(lib),'-lm','-lpthread','-ldl','-o',str(r/'bin/focus-restore')],check=True)
shutil.copy2(old/'bin/focus-asm',r/'bin/focus-base')
# The old baseline here is exactly the original measured binary, without aliases.
want={'_JS_CallInternal','_js_asm_run','_qjs_asm_handler_get_field','_qjs_asm_handler_call_method'}
def syms(p):return {m[2]:m[1] for m in re.finditer(r'^([0-9a-f]+) [tT] (\S+)$',subprocess.check_output(['nm','-n',str(p)],text=True),re.M) if m[2] in want}
x=syms(r/'bin/focus-base');y=syms(r/'bin/focus-restore');assert x==y,(x,y)
# Validate the candidate against directed tests before accepting timings.
checks=[]
with (r/'restore-validation.log').open('w') as f:
 for name in ['test_asm_js_calls','test_asm_raw','test_asm_refcount','test_asm_interrupt']:
  o=root/'.obj-arm64/tests'/(name+'.o');cmd=['clang','-g',str(o),str(lib),'-lm','-lpthread','-ldl','-o',str(v/name)];subprocess.run(cmd,check=True)
  p=subprocess.run([str(v/name)],capture_output=True,text=True,timeout=90);f.write(p.stdout+p.stderr);checks.append(dict(test=name,returncode=p.returncode));assert p.returncode==0,p.stderr
(r/'restore-control.json').write_text(json.dumps({'definition':'only rewrite 16-word final restore block, two padding NOPs after RET, all other text words identical','changed_words':diff,'text_words':len(a),'linked_addresses':x,'checks':checks,'binary_sha256':{n:hashlib.sha256((r/f'bin/focus-{n}').read_bytes()).hexdigest() for n in ['base','restore']}},indent=2)+'\n')
print('Restore control checked: identical layout, direct/capture/interrupt/raw tests pass',flush=True)
