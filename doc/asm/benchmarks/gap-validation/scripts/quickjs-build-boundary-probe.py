from pathlib import Path
import subprocess,re,json,hashlib
root=Path('/Users/wangyimin/workspace/meituan/quickjs');r=root.parent/'quickjs-ic-bench/arm64-gap-validation-20261108';src=r/'source'
p=src/'tools/octane-boundary.c';p.write_text((root/'tools/octane-focus.c').read_text().replace('count > 10000000','count > 100000000'))
for mode,body in [('void',''),('one','return 1;')]:
 d=r/f'boundary-{mode}';d.mkdir(exist_ok=True);script='function runRichards(){'+body+'}\n';(d/'fixture.js').write_text(script)
 subprocess.run([str(root/'.obj-original/source/qjsc'),'-c','-N','fixture','-o',str(d/'fixture.c'),str(d/'fixture.js')],check=True)
 data=(d/'fixture.c').read_text();array=re.search(r'const uint8_t fixture\[\d+\] = \{(.*?)\};',data,re.S)[1];qbc=bytes(int(x,16) for x in re.findall(r'0x([0-9a-f]{2})',array));(d/'richards.js.qbc').write_bytes(qbc)
 (d/'base.js.qbc').symlink_to(root.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode/base.js.qbc')
 (d/'manifest.json').write_text(json.dumps({'kind':'synthetic C-API to one-bytecode-function probe, not Richards','body':body,'bytecode_sha256':hashlib.sha256(qbc).hexdigest()},indent=2)+'\n')
for name in ['c','base','property','entry','lean','both']:
 lib=root/'.obj-original/source/libquickjs.a' if name=='c' else r/name/'libquickjs.a'
 args=['clang','-O2','-g',str(p),str(lib)]
 if name=='c':args+=[str(root.parent/'quickjs-ic-bench/arm64-original-bytecode-20261108/bin/backend-identity.c')]
 subprocess.run([*args,'-lm','-lpthread','-ldl','-o',str(r/f'bin/boundary-{name}')],check=True)
print('C-API boundary probes built')
