from pathlib import Path
import subprocess,shutil,difflib,json,hashlib
root=Path('/Users/wangyimin/workspace/meituan/quickjs')
out=root.parent/'quickjs-ic-bench/arm64-gap-validation-20261108';src=out/'source'
base_lib=root.parent/'quickjs-ic-bench/arm64-reprofile-20261108/bin/libquickjs-final.a'
files=['quickjs.c','quickjs-asm.h','quickjs-asm-aarch64.S','quickjs-asm-base.S.inc','quickjs-asm-control-runtime.inc','quickjs-asm-layout.inc','quickjs-asm-properties.S.inc','tests/test_asm_raw.c']
original={f:(root/f).read_text() for f in files}
start=original['quickjs.c'].index('        JSAsmState state = {',original['quickjs.c'].index(' restart:\n#ifdef JS_ASM_ENABLED'))
end=original['quickjs.c'].index('        int action = asm_throw',start)
lean='''        /* Six duplicate hot fields are deliberately not initialized.
         * ASM reads canonical b/sf/ctx fields directly. The old slots remain
         * in the struct to keep all other offsets and its size identical. */
        JSAsmState state;
        state.pc=pc; state.sp=sp; state.ctx=ctx;
        state.jump_offset=0; state.result=JS_MKVAL(JS_TAG_INT,0);
        state.cursor_delta=0;
        state.caller_ctx=caller_ctx; state.rt=rt; state.b=b; state.sf=sf;
        state.var_refs=var_refs; state.func_obj=func_obj; state.this_obj=this_obj;
        state.new_target=new_target; state.argc=argc; state.argv=argv;
        state.stack_buf=stack_buf;
        memset((char *)&state+196,0,4); /* same argc padding as aggregate build */
'''
derived_checks='''
/* Diagnostic derived-entry layout checks. */
_Static_assert(sizeof(JSAsmState)==216, "same state storage size");
_Static_assert(offsetof(JSAsmState,b)==120 && offsetof(JSAsmState,sf)==128, "state b/sf");
_Static_assert(offsetof(JSFunctionBytecode,byte_code_buf)==24, "bytecode buffer");
_Static_assert(offsetof(JSFunctionBytecode,byte_code_len)==32, "bytecode length");
_Static_assert(offsetof(JSFunctionBytecode,cpool)==80, "constant pool");
_Static_assert(offsetof(JSStackFrame,arg_buf)==24 && offsetof(JSStackFrame,var_buf)==32, "frame slots");
_Static_assert(offsetof(JSContext,interrupt_counter)==552, "interrupt field");
_Static_assert(offsetof(JSAsmState,argc)==192 && offsetof(JSAsmState,argv)==200, "argc padding");
'''
property_code=original['quickjs-asm-properties.S.inc'].replace('''    add w13, w13, #1
    add x14, x12, #JS_ASM_SHAPE_SIZE
    add x14, x14, x13, lsl #2''','''    add x14, x16, x13, lsl #2
    add x14, x14, #4''').replace('''    ldr w17, [x16, #4]
    cmp w17, w3''','''    ldp w11, w17, [x16]
    cmp w17, w3''').replace('''    ldr w15, [x16]
    and w15, w15, #0x03ffffff''','''    and w15, w11, #0x03ffffff''').replace('''Lown_found\\@:
    ldr w11, [x16]
''','''Lown_found\\@:
''')
flags=['-O2','-g','-funsigned-char','-fwrapv','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']
meta={'source_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip(),'base_archive_sha256':hashlib.sha256(base_lib.read_bytes()).hexdigest(),'flags':flags,'variants':{}}
c_object={}
for name in ['alignedentry','alignedlean']:
 for f,text in original.items():(src/f).write_text(text)
 derived=name in ['entry','lean','both','alignedentry','alignedlean'];partial=name in ['lean','both','alignedlean'];prop=name in ['property','both']
 if prop:(src/'quickjs-asm-properties.S.inc').write_text(property_code)
 if derived:
  s=original['quickjs.c']
  if partial:s=s[:start]+lean+s[end:]
  s=s.replace('action = js_asm_run(&state, action);','action = js_asm_run_derived(&state, action, b, sf);',1)
  (src/'quickjs.c').write_text(s)
  p=src/'quickjs-asm.h';p.write_text(p.read_text().replace('int js_asm_run(JSAsmState *s, int action);','int js_asm_run(JSAsmState *s, int action);\nint js_asm_run_derived(JSAsmState *s, int action, JSFunctionBytecode *b, JSStackFrame *sf);'))
  p=src/'quickjs-asm-layout.inc';p.write_text(p.read_text()+derived_checks)
  p=src/'quickjs-asm-aarch64.S';s=p.read_text()
  s=s.replace('''C_SYMBOL(js_asm_run):
    .cfi_startproc
''','''C_SYMBOL(js_asm_run):
    .cfi_startproc
    ldr x2, [x0, #120]
    ldr x3, [x0, #128]
    b Lderived_enter
.global C_SYMBOL(js_asm_run_derived)
HIDDEN js_asm_run_derived
#ifdef __APPLE__
.alt_entry C_SYMBOL(js_asm_run_derived)
#else
.type js_asm_run_derived, %function
#endif
C_SYMBOL(js_asm_run_derived):
Lderived_enter:
''',1)
  s=s.replace('    ldr x24, [x19, #JS_ASM_BYTE_CODE]','    ldr x24, [x2, #24]',1)
  s=s.replace('''    ldp x25, x26, [x19, #JS_ASM_VAR_BUF]
    ldr x27, [x19, #JS_ASM_CPOOL]
    ldr x28, [x19, #JS_ASM_INTERRUPT]''','''    ldp x26, x25, [x3, #24]
    ldr x27, [x2, #80]
    ldr x28, [x19, #JS_ASM_CTX]
    add x28, x28, #552''',1)
  s=s.replace('    ldr x12, [x19, #JS_ASM_BYTE_CODE]','    ldr x12, [x19, #120]\n    ldr x12, [x12, #24]')
  p.write_text(s)
  p=src/'quickjs-asm-base.S.inc';s=p.read_text().replace('    ldr x12, [x19, #JS_ASM_BYTE_CODE]','    ldr x12, [x19, #120]\n    ldr x12, [x12, #24]').replace('    ldr x10, [x19, #JS_ASM_BYTE_CODE_LEN]','    ldr x10, [x19, #120]\n    ldrsw x10, [x10, #32]');p.write_text(s)
  p=src/'quickjs-asm-control-runtime.inc';p.write_text(p.read_text().replace('s->pc - s->byte_code - 1','s->pc - s->b->byte_code_buf - 1'))
  p=src/'tests/test_asm_raw.c';p.write_text(p.read_text().replace('    sf.cur_func = JS_UNDEFINED;','    sf.cur_func = JS_UNDEFINED;\n    sf.arg_buf=args; sf.var_buf=locals;'))
 if name.startswith('aligned'):
  p=src/'quickjs-asm-aarch64.S';s=p.read_text().replace('.p2align 4\n.global C_SYMBOL(js_asm_run)', '.p2align 12\n.global C_SYMBOL(js_asm_run)',1).replace('#include "quickjs-asm-base.S.inc"','.p2align 6\n#include "quickjs-asm-base.S.inc"',1);p.write_text(s)
  p=src/'quickjs-asm-control-runtime.inc';s=p.read_text().replace('JSValue js_asm_control_call_method(', '__attribute__((aligned(4096)))\nJSValue js_asm_control_call_method(',1);p.write_text(s)
 v=out/name;v.mkdir(exist_ok=True)
 patches=[]
 for f,old in original.items():
  new=(src/f).read_text();patches.extend(difflib.unified_diff(old.splitlines(keepends=True),new.splitlines(keepends=True),fromfile='a/'+f,tofile='b/'+f,n=0))
 (v/'changes.patch').write_text(''.join(patches))
 key='lean' if partial else 'entry' if derived else 'base'
 if key in c_object:shutil.copyfile(c_object[key],v/'quickjs.o')
 else:
  subprocess.run(['clang',*flags,'-c',str(src/'quickjs.c'),'-o',str(v/'quickjs.o')],check=True)
  c_object[key]=v/'quickjs.o'
 subprocess.run(['clang','-g','-DCONFIG_ASM_AARCH64','-DCONFIG_TEMPORAL_INTL','-c',str(src/'quickjs-asm-aarch64.S'),'-o',str(v/'quickjs-asm-aarch64.o')],check=True)
 lib=v/'libquickjs.a';shutil.copyfile(base_lib,lib)
 subprocess.run(['ar','r',str(lib),str(v/'quickjs.o'),str(v/'quickjs-asm-aarch64.o')],check=True)
 subprocess.run(['clang','-O2','-g',str(root/'tools/octane-focus.c'),str(lib),'-lm','-lpthread','-ldl','-o',str(out/f'bin/focus-{name}')],check=True)
 # Shared public-driver objects; each diagnostic archive supplies its own core.
 subprocess.run(['clang','-g',str(root/'.obj-arm64/qjs.o'),str(root/'.obj-arm64/repl.o'),str(lib),'-lm','-lpthread','-ldl','-o',str(out/f'bin/qjs-{name}')],check=True)
 if derived:
  for test in ['test_asm_raw','test_asm_refcount']:
   obj=v/(test+'.o');subprocess.run(['clang',*flags,'-c',str(src/f'tests/{test}.c'),'-o',str(obj)],check=True)
   subprocess.run(['clang','-g',str(obj),str(lib),'-lm','-lpthread','-ldl','-o',str(out/f'bin/{test}-{name}')],check=True)
 meta['variants'][name]={'derived_entry':derived,'partial_state_init':partial,'property_pair':prop,'core_sha256':hashlib.sha256((v/'quickjs.o').read_bytes()).hexdigest(),'asm_sha256':hashlib.sha256((v/'quickjs-asm-aarch64.o').read_bytes()).hexdigest(),'binary_sha256':hashlib.sha256((out/f'bin/focus-{name}').read_bytes()).hexdigest()}
 (out/'aligned-build-metadata.json').write_text(json.dumps(meta,indent=2)+'\n');print('built',name,flush=True)
shutil.copy2(root.parent/'quickjs-ic-bench/arm64-reprofile-20261108/bin/focus-c',out/'bin/focus-c')
print('all diagnostic variants built',flush=True)
