#!/usr/bin/env python3
"""Observe GC counts around micro loops in private CLIs, without timing claims."""
import json,shutil,subprocess,hashlib
from pathlib import Path
root=Path.cwd();out=root/'.obj-native-small/gc-observer';out.mkdir(parents=True,exist_ok=False)
def run(args):return subprocess.check_output(list(map(str,args)),text=True,stderr=subprocess.STDOUT)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
probe=root/'.obj-splay-diagnosis/final-build'
src=(root/'quickjs.c').read_text();patched=src.replace('void JS_RunGC(JSRuntime *rt)\n{\n    JS_RunGCInternal(rt, TRUE);\n}', 'extern void qjs_splay_gc_begin(size_t size, size_t threshold);\nextern void qjs_splay_gc_end(size_t after);\nvoid JS_RunGC(JSRuntime *rt)\n{\n    qjs_splay_gc_begin(rt->malloc_ctx.malloc_state.malloc_size,rt->malloc_gc_threshold);\n    JS_RunGCInternal(rt, TRUE);\n    qjs_splay_gc_end(rt->malloc_ctx.malloc_state.malloc_size);\n}')
assert patched==(probe/'quickjs.c').read_text(),'stale reused observer object'
shutil.copy2(probe/'quickjs.o',out/'quickjs.o')
cli=(root/'qjs.c').read_text();at=cli.index('/* also used to initialize the worker context */')
cli=cli[:at]+'''static uint64_t diag_gc_count;
void qjs_splay_gc_begin(size_t size, size_t threshold) { diag_gc_count++; }
void qjs_splay_gc_end(size_t after) { }
static JSValue js_diag_gc_count(JSContext *ctx, JSValueConst self, int argc, JSValueConst *argv) {
    return JS_NewInt64(ctx, diag_gc_count);
}
'''+cli[at:]
needle='    /* system modules */';assert needle in cli
cli=cli.replace(needle,'''    JSValue global=JS_GetGlobalObject(ctx);
    JS_SetPropertyStr(ctx,global,"__diag_gc_count",JS_NewCFunction(ctx,js_diag_gc_count,"__diag_gc_count",0));
    JS_FreeValue(ctx,global);
'''+needle)
(out/'qjs.c').write_text(cli)
version=(root/'VERSION').read_text().strip()
run(['clang','-g','-O2','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE','-DCONFIG_TEMPORAL_INTL','-DCONFIG_VERSION="'+version+'"','-I'+str(root),'-c',out/'qjs.c','-o',out/'cli.o'])
js=Path(__file__).with_name('micro.js').read_text().replace('const begin=Date.now();','const gc_begin=__diag_gc_count();\nconst begin=Date.now();').replace('print(JSON.stringify({name,n,checksum,wall_ms:Date.now()-begin}));','const elapsed=Date.now()-begin;\nconst gc_end=__diag_gc_count();\nprint(JSON.stringify({name,n,checksum,wall_ms:elapsed,gc_in_timed_region:gc_end-gc_begin}));')
(out/'micro.js').write_text(js);records=[]
for label,base in [('before',root/'.obj-reference-ir/verified/tos'),('after',root/'.obj-native-ir/abi-final/tos')]:
 lib=out/(label+'.a');shutil.copy2(base/'libquickjs.a',lib);run(['ar','r',lib,out/'quickjs.o'])
 exe=out/label;repl=root.parent/'quickjs-llvm-handlers/.obj-handlerc-all-ir/stage1/tos/repl.o'
 run(['clang','-g','-rdynamic','-o',exe,out/'cli.o',repl,lib,'-lm','-lpthread','-ldl'])
 for case in ['loop','call0','call1','method3','missing','locals8','constructor']:
  record=json.loads(run([exe,out/'micro.js',case,'20000000']));record['variant']=label;records.append(record)
  print(label,case,record['gc_in_timed_region'],flush=True)
assert all(x['gc_in_timed_region']==0 for x in records)
proof={'diagnostic_only':True,'production_qjs_source_sha256':sha(root/'qjs.c'),'production_quickjs_source_sha256':sha(root/'quickjs.c'),'shared_gc_observer_object_sha256':sha(out/'quickjs.o'),'cli_source_sha256':sha(out/'qjs.c'),'micro_source_sha256':sha(out/'micro.js'),'records':records}
(out/'proof.json').write_text(json.dumps(proof,indent=2)+'\n')
