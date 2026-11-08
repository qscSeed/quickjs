from pathlib import Path
import subprocess,shutil,json,re,hashlib
root=Path('/Users/wangyimin/workspace/meituan/quickjs');r=root.parent/'quickjs-ic-bench/arm64-execution-tuning-20261109';(r/'bin').mkdir(parents=True,exist_ok=True)
orig=(root/'quickjs-asm-calls.S.inc').read_text();entry=(root/'quickjs-asm-aarch64.S').read_text();region=orig[orig.index('Ljs_release_locals:'):orig.index('Ljs_locals_done:')]
clean='''Ljs_release_locals:
    add x10, sp, #JS_ASM_CHILD_HEADER
    b Ljs_clean_check
Ljs_clean_next:
    add x10, x10, #16
Ljs_clean_check:
    cmp x10, x21
    b.hs Ljs_locals_done
    ldr x2, [x10, #8]
    tbz x2, #63, Ljs_clean_next
    ldr x1, [x10]
    ldur w9, [x1, #-4]
    subs w9, w9, #1
    stur w9, [x1, #-4]
    b.gt Ljs_clean_next
    stp x10, x11, [sp, #-16]!
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x19
    CALL_C js_asm_destroy_value
    ldp x10, x11, [sp], #16
    b Ljs_clean_next
'''
pad='    .fill (192 - (. - Ljs_release_locals)) / 4, 4, 0xd503201f\n'
meta={'base_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip(),'constraints':'execution path only; no GC, benchmark, stack limit or bytecode changes','variants':{}}
for name in ['base','padded','clean','guard','ret30','all']:
 v=r/name;v.mkdir(exist_ok=True);s=orig
 if name!='base':s=s.replace(region,(clean if name in ['clean','all'] else region)+pad)
 if name in ['guard','all']:
  needle='    ldrb w10, [x9, #JS_ASM_B_FLAGS]\n    tst w10, #0x30\n    b.ne Ljs_call_slow';assert needle in s;s=s.replace(needle,'    nop\n    nop\n    nop',1)
 if name in ['ret30','all']:s=s.replace('    ldr x17, [sp, #JS_ASM_CHILD_CONTINUE]','    ldr x30, [sp, #JS_ASM_CHILD_CONTINUE]',1).replace('    ret x17','    ret x30',1)
 (v/'calls.S.inc').write_text(s);(v/'entry.S').write_text(entry.replace('#include "quickjs-asm-calls.S.inc"',f'#include "{v}/calls.S.inc"'))
 obj=v/'quickjs-asm-aarch64.o';subprocess.run(['clang','-g','-DCONFIG_ASM_AARCH64','-I'+str(root),'-c',str(v/'entry.S'),'-o',str(obj)],check=True)
 lib=v/'libquickjs.a';shutil.copy2(root/'libquickjs.a',lib);subprocess.run(['ar','rcs',str(lib),str(obj)],check=True)
 binary=r/f'bin/focus-{name}';subprocess.run(['clang','-O2','-g',str(root/'tools/octane-focus.c'),str(lib),'-lm','-lpthread','-ldl','-o',str(binary)],check=True)
 checks=[]
 with (v/'validation.log').open('w') as f:
  for test in ['test_asm_js_calls','test_asm_raw','test_asm_refcount','test_asm_interrupt']:
   subprocess.run(['clang','-g',str(root/'.obj-arm64/tests'/(test+'.o')),str(lib),'-lm','-lpthread','-ldl','-o',str(v/test)],check=True)
   p=subprocess.run([str(v/test)],capture_output=True,text=True,timeout=90);f.write(p.stdout+p.stderr);assert p.returncode==0,(name,test,p.stderr);checks.append(test)
 meta['variants'][name]={'binary_sha256':hashlib.sha256(binary.read_bytes()).hexdigest(),'checks':checks}
# All padded controls share addresses, so guard/RET/cleanup changes do not move other handlers.
want={'_JS_CallInternal','_js_asm_run','_qjs_asm_handler_get_field','_qjs_asm_handler_if_false8','_qjs_asm_handler_call_method'}
def syms(p):return {m[2]:m[1] for m in re.finditer(r'^([0-9a-f]+) [tT] (\S+)$',subprocess.check_output(['nm','-n',str(p)],text=True),re.M) if m[2] in want}
positions={n:syms(r/f'bin/focus-{n}') for n in ['padded','clean','guard','ret30','all']};assert all(x==positions['padded'] for x in positions.values()),positions
meta['matched_addresses']=positions['padded'];(r/'build.json').write_text(json.dumps(meta,indent=2)+'\n');print('Six variants built; directed checks pass; padded addresses match',flush=True)
