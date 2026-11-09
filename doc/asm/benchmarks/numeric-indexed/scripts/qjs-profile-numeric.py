from pathlib import Path
import subprocess,shutil,os,json
root=Path('/Users/wangyimin/workspace/meituan/quickjs');r=root.parent/'quickjs-ic-bench/arm64-numeric-paths-20261109';d=r/'diagnostic';d.mkdir(exist_ok=True)
for name in ['quickjs.c','quickjs-asm-bridge.inc','quickjs-asm-arithmetic-runtime.inc','quickjs-asm-control-runtime.inc','quickjs-asm-properties-runtime.inc']:
 shutil.copy2(root/name,d/name)
p=d/'quickjs-asm-arithmetic-runtime.inc';s=p.read_text();i=s.index('_Static_assert');s=s[:i]+'''/* Diagnostic only: never linked into accepted timing binaries. */
static uint64_t diag_arith[256], diag_ctor[256], diag_native[256], diag_key[256];
static void __attribute__((destructor)) dump_numeric_diag(void)
{
    const char *path = getenv("QJS_NUMERIC_DIAG");
    if (!path) return;
    FILE *out = fopen(path, "w");
    if (!out) return;
    for (int i = 0; i < 256; i++) {
        if (diag_arith[i]) fprintf(out, "arith %d %" PRIu64 "\\n", i, diag_arith[i]);
        if (diag_ctor[i]) fprintf(out, "ctor-class %d %" PRIu64 "\\n", i, diag_ctor[i]);
        if (diag_native[i]) fprintf(out, "call-class %d %" PRIu64 "\\n", i, diag_native[i]);
        if (diag_key[i]) fprintf(out, "get-key-class %d %" PRIu64 "\\n", i, diag_key[i]);
    }
    fclose(out);
}
static void diag_class(uint64_t *counts, JSValue value)
{
    unsigned id = JS_IsObject(value) ? JS_VALUE_GET_OBJ(value)->class_id : 0;
    __atomic_fetch_add(&counts[id < 256 ? id : 255], 1, __ATOMIC_RELAXED);
}
'''+s[i:];s=s.replace('    s->sf->cur_pc = s->pc; \\', '    __atomic_fetch_add(&diag_arith[OP_ ## name], 1, __ATOMIC_RELAXED); \\\n    s->sf->cur_pc = s->pc; \\',1);p.write_text(s)
p=d/'quickjs-asm-control-runtime.inc';s=p.read_text()
for fn,counter in [('js_asm_control_call(', 'diag_native'),('js_asm_control_call_method(', 'diag_native'),('js_asm_control_call_constructor(', 'diag_ctor')]:
 a=s.index(fn);b=s.index('{',a);s=s[:b+1]+f'\n    diag_class({counter}, func);'+s[b+1:]
p.write_text(s)
p=d/'quickjs-asm-properties-runtime.inc';s=p.read_text();a=s.index('js_asm_rt_get_key(');b=s.index('{',a);s=s[:b+1]+'\n    diag_class(diag_key, obj);'+s[b+1:];p.write_text(s)
flags=['-O2','-g','-I'+str(root),'-funsigned-char','-fwrapv','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE']
subprocess.run(['clang',*flags,'-c',str(d/'quickjs.c'),'-o',str(d/'quickjs.o')],check=True)
lib=d/'libquickjs.a';shutil.copy2(root/'libquickjs.a',lib);subprocess.run(['ar','rcs',str(lib),str(d/'quickjs.o')],check=True)
for n in ['control','div','neg','both']:
 obj=r/n/'quickjs-asm-aarch64.o';exe=d/f'focus-{n}'
 subprocess.run(['clang','-O2','-g',str(r.parent/'arm64-cached-fields-20261109/property-focus.c'),str(obj),str(lib),'-lm','-lpthread','-ldl','-o',str(exe)],check=True)
 cmd=[str(exe),str(r.parent/'arm64-bytecode-20261108/bytecode'),'raytrace','100','5'];p=subprocess.run(cmd,capture_output=True,text=True,env={**os.environ,'TZ':'UTC','QJS_NUMERIC_DIAG':str(d/f'{n}.txt')},timeout=120);(d/f'{n}.log').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr;print(n,(d/f'{n}.txt').read_text(),flush=True)
