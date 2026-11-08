from pathlib import Path
import subprocess,shutil
root=Path('/Users/wangyimin/workspace/meituan/quickjs');out=root.parent/'quickjs-ic-bench/arm64-hotspots-20261108';src=out/'source'
files=['quickjs-asm-aarch64.S','quickjs-asm-bindings.S.inc','quickjs-asm-arithmetic.S.inc','quickjs-asm-control.S.inc']
original={name:subprocess.check_output(['git','show','HEAD:'+name],cwd=root,text=True) for name in files}
# Save exact diagnostic changes before replacing the assembly source for ablations.
(out/'instrumentation.patch').write_text(subprocess.check_output(['diff','-u',str(root/'quickjs-asm-aarch64.S'),str(src/'quickjs-asm-aarch64.S')],text=True) if False else '')
for name in ['quickjs-asm-aarch64.S','quickjs-asm-bridge.inc','quickjs.c','tools/octane-focus.c']:
 r=subprocess.run(['diff','-u',str(root/name),str(src/name)],capture_output=True,text=True)
 with (out/'instrumentation.patch').open('a') as f:f.write(r.stdout)
metadata=original['quickjs-asm-bindings.S.inc']
for name in ['get_var','get_var_undef']:
 prefix=f'Lbind_{name}:\n    ldrh w1, [x20], #2\n'
 old=prefix+'    BIND_SYNC\n    CALL_C js_asm_binding_info\n    ldp x3, x4, [x0]\n'
 new=prefix+f'''    LOAD_VAR_REF_SLOT
    ldp x3, x4, [x10]
    cmp x4, #4
    b.ne Ldiag_{name}_ready
    ldurh w1, [x20, #-2]
    BIND_SYNC
    CALL_C js_asm_binding_info
    ldp x3, x4, [x0]
Ldiag_{name}_ready:
'''
 assert old in metadata;metadata=metadata.replace(old,new,1)
control=original['quickjs-asm-control.S.inc'].replace('''Lcontrol_push_this:
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x19
    CALL_C js_asm_control_strict_this''','''Lcontrol_push_this:
    ldr x9, [x19, #128] // JSAsmState.sf
    ldr w0, [x9, #60] // JSStackFrame.js_mode
    and w0, w0, #1''')
compare=r'''
/* Diagnostic fast paths: original object/null/undefined equality cases. */
.macro DIAG_EQUAL invert=0, strict=0
    ldp x3, x4, [x21, #-32]
    ldp x5, x6, [x21, #-16]
    cmn x4, #1
    b.ne Ldiag_null\@
    cmn x6, #1
    b.ne Ldiag_obj_other\@
    cmp x3, x5
    cset w11, eq
    b Ldiag_equal_done\@
Ldiag_obj_other\@:
    .if \strict
    mov w11, #0
    .else
    sub x9, x6, #2
    cmp x9, #1
    b.hi Ldiag_equal_miss\@
    ldrb w11, [x3, #17]
    and w11, w11, #1
    .endif
    b Ldiag_equal_done\@
Ldiag_null\@:
    sub x9, x4, #2
    cmp x9, #1
    b.hi Ldiag_equal_miss\@
    .if \strict
    cmp x4, x6
    cset w11, eq
    .else
    sub x9, x6, #2
    cmp x9, #1
    b.hi Ldiag_null_object\@
    mov w11, #1
    b Ldiag_equal_done\@
Ldiag_null_object\@:
    cmn x6, #1
    b.ne Ldiag_equal_miss\@
    ldrb w11, [x5, #17]
    and w11, w11, #1
    .endif
Ldiag_equal_done\@:
    .if \invert
    eor w11, w11, #1
    .endif
    ARITH_BOOL_FINISH 2
Ldiag_equal_miss\@:
.endm
'''
arith=original['quickjs-asm-arithmetic.S.inc'];idx=arith.index('/* Read two integers');arith=arith[:idx]+compare+'\n'+arith[idx:]
arith=arith.replace('Larith_slow_\\name:\n','''Larith_slow_\name:
    .ifc \name,eq
    DIAG_EQUAL 0
    .endif
    .ifc \name,neq
    DIAG_EQUAL 1
    .endif
''') if False else arith
# ARITH_SLOW expands after DIAG_EQUAL has been defined.
arith=arith.replace('Larith_slow_\\name:\n', 'Larith_slow_\\name:\n    .ifc \\name,eq\n    DIAG_EQUAL 0\n    .endif\n    .ifc \\name,neq\n    DIAG_EQUAL 1\n    .endif\n',1)
arith=arith.replace('Larith_slow_strict_eq:\n','Larith_slow_strict_eq:\n    DIAG_EQUAL 0, 1\n').replace('Larith_slow_strict_neq:\n','Larith_slow_strict_neq:\n    DIAG_EQUAL 1, 1\n')
for variant in ['metadata','compare','combined']:
 for name,text in original.items():(src/name).write_text(text)
 if variant in ['metadata','combined']:
  (src/'quickjs-asm-bindings.S.inc').write_text(metadata);(src/'quickjs-asm-control.S.inc').write_text(control)
 if variant in ['compare','combined']:(src/'quickjs-asm-arithmetic.S.inc').write_text(arith)
 vdir=out/variant;vdir.mkdir(exist_ok=True)
 for name in files:
  diff=subprocess.run(['diff','-u',str(root/name),str(src/name)],capture_output=True,text=True)
  with (vdir/'changes.patch').open('a') as f:f.write(diff.stdout)
 subprocess.run(['clang','-g','-DCONFIG_ASM_AARCH64','-DCONFIG_TEMPORAL_INTL','-c',str(src/'quickjs-asm-aarch64.S'),'-o',str(vdir/'quickjs-asm-aarch64.o')],check=True)
 lib=vdir/'libquickjs.a';shutil.copyfile(root.parent/'quickjs-ic-bench/arm64-opt3-bytecode-20261108/bin/libquickjs-asm.a',lib)
 subprocess.run(['ar','r',str(lib),str(vdir/'quickjs-asm-aarch64.o')],check=True)
 subprocess.run(['clang','-O2','-g',str(root/'tools/octane-focus.c'),str(lib),'-lm','-lpthread','-ldl','-o',str(out/f'bin/focus-{variant}')],check=True)
 print('built',variant,flush=True)
