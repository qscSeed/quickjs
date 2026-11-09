from pathlib import Path
import subprocess,shutil,os,json
root=Path('/Users/wangyimin/workspace/meituan/quickjs');r=root.parent/'quickjs-ic-bench/arm64-numeric-paths-20261109';d=r/'truthy-diagnostic';d.mkdir()
for name in ['quickjs.c','quickjs-asm-bridge.inc','quickjs-asm-arithmetic-runtime.inc']:shutil.copy2(root/name,d/name)
p=d/'quickjs-asm-arithmetic-runtime.inc';s=p.read_text();a=s.index('int js_asm_truthy(');s=s[:a]+'''/* Diagnostic only; never use its timing as performance evidence. */
static uint64_t truthy_counts[32];
static void __attribute__((destructor)) dump_truthy_counts(void)
{
    const char *path = getenv("QJS_TRUTHY_DIAG");
    if (!path) return;
    FILE *out = fopen(path, "w");
    if (!out) return;
    for (int i = 0; i < 32; i++)
        if (truthy_counts[i]) fprintf(out, "tag %d %" PRIu64 "\\n", i - 16, truthy_counts[i]);
    fclose(out);
}
'''+s[a:];a=s.index('int js_asm_truthy(');b=s.index('{',a);s=s[:b+1]+'''\n    unsigned index = JS_VALUE_GET_TAG(value) + 16;
    if (index < 32) __atomic_fetch_add(&truthy_counts[index], 1, __ATOMIC_RELAXED);
'''+s[b+1:];p.write_text(s)
flags=['-O2','-g','-I'+str(root),'-funsigned-char','-fwrapv','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE']
subprocess.run(['clang',*flags,'-c',str(d/'quickjs.c'),'-o',str(d/'quickjs.o')],check=True);lib=d/'libquickjs.a';shutil.copy2(root/'libquickjs.a',lib);subprocess.run(['ar','rcs',str(lib),str(d/'quickjs.o')],check=True)
exe=d/'focus';subprocess.run(['clang','-O2','-g',str(r.parent/'arm64-cached-fields-20261109/property-focus.c'),str(lib),'-lm','-lpthread','-ldl','-o',str(exe)],check=True)
for case,n,w in [('raytrace',100,5),('regexp',20,2),('navier-stokes',100,5),('box2d',100,5)]:
 p=subprocess.run([str(exe),str(r.parent/'arm64-bytecode-20261108/bytecode'),case,str(n),str(w)],capture_output=True,text=True,env={**os.environ,'TZ':'UTC','QJS_TRUTHY_DIAG':str(d/(case+'.txt'))},timeout=180);(d/(case+'.log')).write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr;print(case,(d/(case+'.txt')).read_text(),flush=True)
