from pathlib import Path
import subprocess,shutil,os
root=Path('/Users/wangyimin/workspace/meituan/quickjs');d=root.parent/'quickjs-ic-bench/arm64-small-apply-20261109';v=d/'diagnostic';v.mkdir();s=(root/'quickjs.c').read_text()+'''
static void __attribute__((destructor)) dump_apply_count(void) {
 const char *p=getenv("QJS_APPLY_DIAG"); if(!p)return;
 FILE *f=fopen(p,"w");if(!f)return;
 fprintf(f,"small-apply %u\\nbase-constructor %u\\nordinary-C-fallback %u\\n",js_asm_test_small_apply_calls,js_asm_test_base_constructor_entries,js_asm_test_c_bytecode_calls);fclose(f);
}
''';(v/'quickjs.c').write_text(s);flags=['-O2','-g','-I'+str(root),'-funsigned-char','-fwrapv','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE','-DCONFIG_ASM_CALL_TEST'];subprocess.run(['clang',*flags,'-c',str(v/'quickjs.c'),'-o',str(v/'quickjs.o')],check=True);lib=v/'libquickjs.a';shutil.copy2(root/'libquickjs.a',lib);subprocess.run(['ar','rcs',str(lib),str(v/'quickjs.o')],check=True);exe=v/'focus';subprocess.run(['clang','-O2','-g',str(root.parent/'quickjs-ic-bench/arm64-cached-fields-20261109/property-focus.c'),str(lib),'-lm','-lpthread','-ldl','-o',str(exe)],check=True)
for case,n,w in [('raytrace',100,5),('navier-stokes',60,5)]:
 p=subprocess.run([str(exe),str(root.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode'),case,str(n),str(w)],capture_output=True,text=True,env={**os.environ,'TZ':'UTC','QJS_APPLY_DIAG':str(v/(case+'.txt'))},timeout=120);(v/(case+'.log')).write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr;print(case,(v/(case+'.txt')).read_text(),flush=True)
