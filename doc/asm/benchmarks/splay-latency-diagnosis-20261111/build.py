#!/usr/bin/env python3
"""Build separate clock-only / GC-probed diagnostics from frozen native objects."""
from pathlib import Path
import argparse,hashlib,json,shutil,subprocess
ROOT=Path(__file__).resolve().parents[4]
HERE=Path(__file__).resolve().parent
p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path);p.add_argument('--gc-object',type=Path);a=p.parse_args()
out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
def run(c):subprocess.run(list(map(str,c)),check=True,cwd=ROOT,capture_output=True)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
src=(ROOT/'tools/octane-bytecode.c').read_text()
src=src.replace('#include "../quickjs.h"','#include "quickjs.h"').replace('#include "../quickjs-libc.h"','#include "quickjs-libc.h"')
src=src.replace('static unsigned load_count;','static unsigned load_count;\n#include "'+str(HERE/'probe.inc')+'"')
old='    return JS_NewFloat64(ctx, ts.tv_sec * 1000.0 + ts.tv_nsec / 1000000.0);'
assert old in src;src=src.replace(old,'    double now = ts.tv_sec * 1000.0 + ts.tv_nsec / 1000000.0;\n    diag_point(now);\n    return JS_NewFloat64(ctx, now);')
old='    JS_FreeCString(ctx, name);\n    return value;';assert old in src
src=src.replace(old,'    if (!JS_IsException(value) && diag_loaded(ctx,name)<0) { JS_FreeValue(ctx,value); value=JS_EXCEPTION; }\n'+old)
old='    JS_FreeContext(ctx);';assert old in src
src=src.replace(old,'    if (diag_dump()<0) status=1;\n'+old)
# Prefix mode preserves the complete suite array/root set. It only passes
# the names after Splay through the framework's existing skip argument.
old='    for (uint32_t i = 0; i < count; i++) {'
new='''    if (getenv("QJS_SPLAY_PREFIX")) {
        for (uint32_t i=0;i<count;i++) {
            JSValue item=JS_GetPropertyUint32(ctx,suites,i);
            JSValue name=JS_GetPropertyStr(ctx,item,"name");
            int match=JS_StrictEq(ctx,name,data[1]);
            JS_FreeValue(ctx,name);JS_FreeValue(ctx,item);
            if (match) {
                for (uint32_t j=i+1;j<count;j++) {
                    JSValue later=JS_GetPropertyUint32(ctx,suites,j);
                    JSValue later_name=JS_GetPropertyStr(ctx,later,"name");
                    JS_FreeValue(ctx,later);
                    if (JS_SetPropertyUint32(ctx,filtered,j-i-1,later_name)<0) goto fail;
                }
                JSValue args[2]={argv[0],filtered};
                JSValue result=JS_Call(ctx,data[0],this_val,2,args);
                JS_FreeValue(ctx,filtered);JS_FreeValue(ctx,suites);
                return result;
            }
        }
        goto fail;
    }
'''+old
assert old in src;src=src.replace(old,new)
(out/'runner.c').write_text(src)
# Instrument only the public tracing-GC entry; both compared versions receive
# the exact same replacement C object. Production sources/libraries are untouched.
csrc=(ROOT/'quickjs.c').read_text()
old='void JS_RunGC(JSRuntime *rt)\n{\n    JS_RunGCInternal(rt, TRUE);\n}'
new='''extern void qjs_splay_gc_begin(size_t size, size_t threshold);
extern void qjs_splay_gc_end(size_t after);
void JS_RunGC(JSRuntime *rt)
{
    qjs_splay_gc_begin(rt->malloc_ctx.malloc_state.malloc_size,rt->malloc_gc_threshold);
    JS_RunGCInternal(rt, TRUE);
    qjs_splay_gc_end(rt->malloc_ctx.malloc_state.malloc_size);
}'''
assert old in csrc;csrc=csrc.replace(old,new);(out/'quickjs.c').write_text(csrc)
flags=['clang','-O2','-g','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="'+(ROOT/'VERSION').read_text().strip()+'"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE','-I'+str(ROOT)]
if a.gc_object:
    assert digest(a.gc_object.resolve().parent/'quickjs.c')==digest(out/'quickjs.c'),'stale diagnostic GC object source'
    shutil.copy2(a.gc_object,out/'quickjs.o')
else:run([*flags,'-c',out/'quickjs.c','-o',out/'quickjs.o'])
paths={'base215':ROOT/'.obj-layered/layer215-final/build/tos','final250':ROOT/'.obj-all250/250-checkpoint/tos'}
proof={'production_runner_source_sha256':digest(ROOT/'tools/octane-bytecode.c'),'quickjs_source_sha256':digest(ROOT/'quickjs.c'),'probe_sha256':digest(HERE/'probe.inc'),'instrumented_C_sha256':digest(out/'quickjs.c'),'runner_C_sha256':digest(out/'runner.c'),'gc_object_sha256':digest(out/'quickjs.o'),'compile_C':flags,'variants':{}}
for name,base in paths.items():
 for gc in (False,True):
    tag=name+('-gc' if gc else '-clock');lib=base/'libquickjs.a'
    if gc:
        lib=out/(tag+'.a');shutil.copy2(base/'libquickjs.a',lib);run(['ar','r',lib,out/'quickjs.o'])
    binary=out/tag
    run(['clang','-O2','-g','-I'+str(ROOT),out/'runner.c',lib,'-lm','-lpthread','-ldl','-o',binary])
    proof['variants'][tag]={'binary_sha256':digest(binary),'source_library_sha256':digest(base/'libquickjs.a'),'library_sha256':digest(lib),'GC_probed':gc}
(out/'proof.json').write_text(json.dumps(proof,indent=2)+'\n')
print(out)
