from pathlib import Path
import subprocess,re,json,hashlib
root=Path('/Users/wangyimin/workspace/meituan/quickjs');r=root.parent/'quickjs-ic-bench/arm64-gap-validation-20261108';src=r/'source'
s=(src/'tools/octane-jsedge.c').read_text();s=s.replace('''        if (JS_SetPropertyStr(ctx,global,"callee",JS_NewCFunction(ctx,native_one,"callee",0))<0) abort();''','''        JSValue holder=JS_GetPropertyStr(ctx,global,"holder");
        if (JS_SetPropertyStr(ctx,holder,"callee",JS_NewCFunction(ctx,native_one,"callee",0))<0) abort();
        JS_FreeValue(ctx,holder);''');p=src/'tools/octane-methodedge.c';p.write_text(s)
for kind,args in [('method0',''),('method1','1')]:
 d=r/(kind+'-fixture');d.mkdir(exist_ok=True)
 script='function jsLeaf('+('a' if args else '')+'){return 1;} var holder={callee:jsLeaf}; function runRichards(){var sum=0;\n'+(('sum+=holder.callee('+args+');\n')*1000)+'if(sum!==1000)throw Error("calls");}\n';(d/'fixture.js').write_text(script)
 subprocess.run([str(root/'.obj-original/source/qjsc'),'-c','-N','fixture','-o',str(d/'fixture.c'),str(d/'fixture.js')],check=True)
 c=(d/'fixture.c').read_text();array=re.search(r'const uint8_t fixture\[\d+\] = \{(.*?)\};',c,re.S)[1];qbc=bytes(int(x,16) for x in re.findall(r'0x([0-9a-f]{2})',array));(d/'richards.js.qbc').write_bytes(qbc);(d/'base.js.qbc').symlink_to(root.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode/base.js.qbc')
 (d/'manifest.json').write_text(json.dumps({'kind':'same serialized unrolled method caller, native/JS target; synthetic, not Richards','argument_count':1 if args else 0,'inner_calls':1000,'bytecode_sha256':hashlib.sha256(qbc).hexdigest()},indent=2)+'\n')
for name in ['c','base','entry','lean']:
 lib=root/'.obj-original/source/libquickjs.a' if name=='c' else r/name/'libquickjs.a';cmd=['clang','-O2','-g',str(p),str(lib)]
 if name=='c':cmd+=[str(root.parent/'quickjs-ic-bench/arm64-original-bytecode-20261108/bin/backend-identity.c')]
 subprocess.run([*cmd,'-lm','-lpthread','-ldl','-o',str(r/f'bin/methodedge-{name}')],check=True)
print('method edge probes built')
