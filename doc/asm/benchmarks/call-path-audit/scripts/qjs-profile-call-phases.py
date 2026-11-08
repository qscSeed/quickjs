from pathlib import Path
import subprocess,shutil,re,json,time,os
root=Path('/Users/wangyimin/workspace/meituan/quickjs');old=root.parent/'quickjs-ic-bench/arm64-ras-js-calls-20261108';r=root.parent/'quickjs-ic-bench/arm64-call-path-audit-20261108';(r/'bin').mkdir(parents=True,exist_ok=True);(r/'profiles').mkdir(exist_ok=True)
phases=['call_enter','call_checked','copy_args','fill_args','args_ready','init_vars','vars_ready','init_refs','refs_ready','call_slow','call_poll','call_overflow','call_abort','call_return','release_locals','release_local_next','locals_done']
entry=(root/'quickjs-asm-aarch64.S').read_text();needle='/* Absolute handler pointers:';i=entry.index(needle);entry=entry[:i]+''.join(f'PUBLIC_HANDLER phase_{p}, Ljs_{p}\n' for p in phases)+entry[i:]
def textwords(obj):
 s=subprocess.check_output(['/Library/Developer/CommandLineTools/usr/bin/llvm-objdump','-s','--section=__text',str(obj)],text=True)
 return [w for l in s.splitlines() if re.match(r'^\s*[0-9a-f]{4,} ',l) for w in l.split()[1:5]]
meta={}
for name in ['asm','slow']:
 v=r/name;v.mkdir(exist_ok=True)
 calls=(root/'quickjs-asm-calls.S.inc').read_text()
 if name=='slow':calls=calls.replace('Ljs_call_enter:\n    ldr x9, [x1, #JS_ASM_OBJECT_B]','Ljs_call_enter:\n    b Ljs_call_slow',1)
 (v/'calls.S.inc').write_text(calls);(v/'entry.S').write_text(entry.replace('#include "quickjs-asm-calls.S.inc"',f'#include "{v}/calls.S.inc"'))
 obj=v/'quickjs-asm-aarch64.o';subprocess.run(['clang','-g','-I'+str(root),'-DCONFIG_ASM_AARCH64','-c',str(v/'entry.S'),'-o',str(obj)],check=True)
 sourceobj=root/'.obj-arm64/quickjs-asm-aarch64.o' if name=='asm' else old/'slow/quickjs-asm-aarch64.o'
 assert textwords(obj)==textwords(sourceobj),'aliases must not change instructions'
 lib=v/'libquickjs.a';shutil.copy2(old/'bin/libquickjs-ras.a',lib);subprocess.run(['ar','rcs',str(lib),str(obj)],check=True)
 binary=r/f'bin/focus-{name}';subprocess.run(['clang','-O2','-g',str(root/'tools/octane-focus.c'),str(lib),'-lm','-lpthread','-ldl','-o',str(binary)],check=True)
 meta[name]={'only_added_aliases':True,'binary':str(binary)}
for suite in ['richards','typescript']:
 for name in ['asm','slow']:
  ready=r/f'profiles/{suite}-{name}.ready';ready.unlink(missing_ok=True)
  cmd=[str(r/f'bin/focus-{name}'),str(old.parent/'arm64-bytecode-20261108/bytecode'),suite,'100000' if suite=='richards' else '100','30' if suite=='richards' else '1',str(ready)]
  with (r/f'profiles/{suite}-{name}-run.log').open('w') as f:
   p=subprocess.Popen(cmd,stdout=f,stderr=f,env={**os.environ,'TZ':'UTC'})
   try:
    for i in range(600):
     if ready.exists():break
     assert p.poll() is None
     time.sleep(.05)
    assert ready.exists()
    sample=['sample',str(p.pid),'8','1','-file',str(r/f'profiles/{suite}-{name}.txt')]
    s=subprocess.run(sample,capture_output=True,text=True,timeout=30);assert s.returncode==0,s.stderr
    print(suite,name,'sampled',flush=True)
   finally:p.terminate();p.wait(timeout=10)
(r/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
