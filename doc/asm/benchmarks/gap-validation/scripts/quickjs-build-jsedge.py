from pathlib import Path
import subprocess,re,json,hashlib
root=Path('/Users/wangyimin/workspace/meituan/quickjs');r=root.parent/'quickjs-ic-bench/arm64-gap-validation-20261108';src=r/'source'
p=src/'tools/octane-jsedge.c';s=(root/'tools/octane-focus.c').read_text()
s=s.replace('static double monotonic_seconds(void)', '''static JSValue native_one(JSContext *ctx, JSValueConst self, int argc, JSValueConst *argv)
{ (void)ctx;(void)self;(void)argc;(void)argv;return JS_MKVAL(JS_TAG_INT,1); }
static double monotonic_seconds(void)''')
s=s.replace('    JSValue fn = JS_GetPropertyStr(ctx, global, ts ? "runTypescript" : "runRichards");', '''    if (getenv("QJS_DIAG_NATIVE_CALLEE")) {
        if (JS_SetPropertyStr(ctx,global,"callee",JS_NewCFunction(ctx,native_one,"callee",0))<0) abort();
    }
    JSValue fn = JS_GetPropertyStr(ctx, global, ts ? "runTypescript" : "runRichards");''')
p.write_text(s)
d=r/'jsedge-fixture';d.mkdir(exist_ok=True)
script='function jsLeaf(){return 1;} var callee=jsLeaf; function runRichards(){var sum=0;\n'+('sum+=callee();\n'*1000)+'if(sum!==1000)throw Error("calls");}\n';(d/'fixture.js').write_text(script)
subprocess.run([str(root/'.obj-original/source/qjsc'),'-c','-N','fixture','-o',str(d/'fixture.c'),str(d/'fixture.js')],check=True)
c=(d/'fixture.c').read_text();array=re.search(r'const uint8_t fixture\[\d+\] = \{(.*?)\};',c,re.S)[1];qbc=bytes(int(x,16) for x in re.findall(r'0x([0-9a-f]{2})',array));(d/'richards.js.qbc').write_bytes(qbc);(d/'base.js.qbc').symlink_to(root.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode/base.js.qbc')
(d/'manifest.json').write_text(json.dumps({'kind':'synthetic unrolled JS caller, 1000 identical call sites, same bytecode with either native or JS target; not Richards','inner_calls':1000,'bytecode_sha256':hashlib.sha256(qbc).hexdigest()},indent=2)+'\n')
for name in ['c','base','property','entry','lean','both']:
 lib=root/'.obj-original/source/libquickjs.a' if name=='c' else r/name/'libquickjs.a';args=['clang','-O2','-g',str(p),str(lib)]
 if name=='c':args+=[str(root.parent/'quickjs-ic-bench/arm64-original-bytecode-20261108/bin/backend-identity.c')]
 subprocess.run([*args,'-lm','-lpthread','-ldl','-o',str(r/f'bin/jsedge-{name}')],check=True)
print('JS caller edge probes built')
