from pathlib import Path
import subprocess,shutil,json,os
root=Path('/Users/wangyimin/workspace/meituan/quickjs');r=root.parent/'quickjs-ic-bench/arm64-gap-validation-20261108';src=r/'source';v=r/'histogram';v.mkdir(exist_ok=True)
# This separate counted core uses the original production ABI, never a timed binary.
for f in ['quickjs.c','quickjs-asm.h','quickjs-asm-control-runtime.inc','quickjs-asm-layout.inc']:(src/f).write_text((root/f).read_text())
p=src/'quickjs.c';s=p.read_text();at=s.index('/* argv[] is modified if (flags & JS_CALL_FLAG_COPY_ARGV) = 0. */\nstatic JSValue JS_CallInternal')
defs='''static uint64_t diag_call_shape[18], diag_needs_copy, diag_frame_count;
void qjs_diag_reset(void) { memset(diag_call_shape,0,sizeof(diag_call_shape));diag_needs_copy=0;diag_frame_count=0; }
static void __attribute__((destructor)) diag_dump_shape(void) {
 const char *path=getenv("QJS_DIAG_CALL_SHAPE"); if(!path)return; FILE *f=fopen(path,"w");if(!f)return;
 fprintf(f,"frames %" PRIu64 "\\nneeds_arg_copy %" PRIu64 "\\n",diag_frame_count,diag_needs_copy);
 for(unsigned i=0;i<18;i++)fprintf(f,"shape %u %u %" PRIu64 "\\n",i/2,i%2,diag_call_shape[i]);
 fclose(f);
}
''';s=s[:at]+defs+s[at:]
needle='''    b = p->u.func.function_bytecode;

    if (unlikely(argc < b->arg_count || (flags & JS_CALL_FLAG_COPY_ARGV)))''';assert needle in s
s=s.replace(needle,'''    b = p->u.func.function_bytecode;
    diag_frame_count++;
    diag_call_shape[(unsigned)min_int(argc,8)*2+JS_IsObject(this_obj)]++;
    if(argc<b->arg_count || (flags&JS_CALL_FLAG_COPY_ARGV))diag_needs_copy++;

    if (unlikely(argc < b->arg_count || (flags & JS_CALL_FLAG_COPY_ARGV)))''',1);p.write_text(s)
flags=['-O2','-g','-funsigned-char','-fwrapv','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']
subprocess.run(['clang',*flags,'-c',str(p),'-o',str(v/'quickjs.o')],check=True);lib=v/'libquickjs.a';shutil.copyfile(r/'base/libquickjs.a',lib);subprocess.run(['ar','r',str(lib),str(v/'quickjs.o')],check=True)
p=src/'tools/octane-count-shape.c';s=(root/'tools/octane-focus.c').read_text().replace('static double monotonic_seconds(void)','extern void qjs_diag_reset(void);\nstatic double monotonic_seconds(void)').replace('    double start = monotonic_seconds();','    qjs_diag_reset();\n    double start = monotonic_seconds();');p.write_text(s)
exe=r/'bin/count-shape';subprocess.run(['clang','-O2','-g',str(p),str(lib),'-lm','-lpthread','-ldl','-o',str(exe)],check=True)
for suite in ['richards','typescript']:
 f=r/f'histogram/{suite}.txt';cmd=[str(exe),str(root.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode'),suite,'1','1',str(v/'ready')]
 p=subprocess.run(cmd,capture_output=True,text=True,env={**os.environ,'TZ':'UTC','QJS_DIAG_CALL_SHAPE':str(f)},timeout=90);assert p.returncode==0,p.stderr;(v/f'{suite}-run.log').write_text(p.stdout+p.stderr);print(suite,f.read_text())
