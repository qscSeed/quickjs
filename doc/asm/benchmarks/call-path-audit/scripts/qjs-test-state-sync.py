from pathlib import Path
import subprocess,shutil,json,re,os,hashlib
root=Path('/Users/wangyimin/workspace/meituan/quickjs');r=root.parent/'quickjs-ic-bench/arm64-call-path-audit-20261108';old=root.parent/'quickjs-ic-bench/arm64-ras-js-calls-20261108';original=(root/'quickjs-asm-calls.S.inc').read_text();entry=(root/'quickjs-asm-aarch64.S').read_text();flags=['-g','-I'+str(root),'-DCONFIG_ASM_AARCH64']
shutil.copy2(old/'bin/focus-slow',r/'bin/focus-slow')
checks=[]
for name in ['nosync','both','poison']:
 v=r/name;v.mkdir(exist_ok=True)
 s=(r/'restore/calls.S.inc').read_text() if name=='both' else original
 needle='    stp x20, x21, [x19, #JS_ASM_PC]\n    NEXT\nLjs_call_slow:';assert needle in s
 replacement='    nop\n    NEXT\nLjs_call_slow:'
 if name=='poison':replacement='    mov x0, #1\n    mov x2, #3\n    stp x0, x2, [x19, #JS_ASM_PC]\n    NEXT\nLjs_call_slow:'
 s=s.replace(needle,replacement,1).replace('Ljs_call_return:\n    stp x20, x21, [x19, #JS_ASM_PC]','Ljs_call_return:\n    nop',1)
 (v/'calls.S.inc').write_text(s);(v/'entry.S').write_text(entry.replace('#include "quickjs-asm-calls.S.inc"',f'#include "{v}/calls.S.inc"'))
 obj=v/'quickjs-asm-aarch64.o';subprocess.run(['clang',*flags,'-c',str(v/'entry.S'),'-o',str(obj)],check=True)
 lib=v/'libquickjs.a';shutil.copy2(old/'bin/libquickjs-ras.a',lib);subprocess.run(['ar','rcs',str(lib),str(obj)],check=True)
 for binary,source in [(r/f'bin/focus-{name}',root/'tools/octane-focus.c')]:subprocess.run(['clang','-O2','-g',str(source),str(lib),'-lm','-lpthread','-ldl','-o',str(binary)],check=True)
 for test in ['test_asm_js_calls','test_asm_raw','test_asm_refcount','test_asm_interrupt']:
  subprocess.run(['clang','-g',str(root/'.obj-arm64/tests'/(test+'.o')),str(lib),'-lm','-lpthread','-ldl','-o',str(v/test)],check=True)
  p=subprocess.run([str(v/test)],capture_output=True,text=True,timeout=90);checks.append(dict(variant=name,test=test,returncode=p.returncode,output=p.stdout+p.stderr));assert p.returncode==0,p.stderr
 if name=='poison':
  subprocess.run(['clang','-g',str(root/'.obj-arm64/qjs.o'),str(root/'.obj-arm64/repl.o'),str(lib),'-lm','-lpthread','-ldl','-o',str(v/'qjs')],check=True)
  for row in json.loads((old/'validation.json').read_text()):
   cmd=row['command'].copy()
   if cmd[0]!='./qjs':continue
   cmd[0]=str(v/'qjs');p=subprocess.run(cmd,cwd=root,capture_output=True,text=True,env={**os.environ,'TZ':'UTC'},timeout=90);checks.append(dict(variant=name,command=cmd,returncode=p.returncode,output=p.stdout+p.stderr));assert p.returncode==0,(cmd,p.stderr)
  for suite in ['richards','typescript']:
   cmd=[str(r/f'bin/focus-{name}'),str(old.parent/'arm64-bytecode-20261108/bytecode'),suite,'1','1',str(v/'ready')];p=subprocess.run(cmd,capture_output=True,text=True,timeout=90);checks.append(dict(variant=name,command=cmd,returncode=p.returncode,output=p.stdout+p.stderr));assert p.returncode==0,p.stderr
# Assert all timed alternatives retain all instruction addresses and only named blocks differ.
def words(obj):
 text=subprocess.check_output(['/Library/Developer/CommandLineTools/usr/bin/llvm-objdump','-s','--section=__text',str(obj)],text=True)
 return [w for l in text.splitlines() if re.match(r'^\s*[0-9a-f]{4,} ',l) for w in l.split()[1:5]]
a=words(root/'.obj-arm64/quickjs-asm-aarch64.o');diffs={}
for name in ['nosync','both']:
 b=words(r/name/'quickjs-asm-aarch64.o');assert len(a)==len(b);diffs[name]=[i for i,(x,y) in enumerate(zip(a,b)) if x!=y]
assert len(diffs['nosync'])==2,diffs
want={'_JS_CallInternal','_js_asm_run','_qjs_asm_handler_get_field','_qjs_asm_handler_call_method'}
def syms(p):return {m[2]:m[1] for m in re.finditer(r'^([0-9a-f]+) [tT] (\S+)$',subprocess.check_output(['nm','-n',str(p)],text=True),re.M) if m[2] in want}
a=syms(r/'bin/focus-base');assert all(syms(r/f'bin/focus-{n}')==a for n in ['slow','restore','nosync','both'])
(r/'sync-control.json').write_text(json.dumps({'definition':'nosync replaces exactly two unnecessary child entry/exit PC/SP stores with NOP; both also reuses parent-frame/context loads','changed_words':diffs,'linked_addresses':a,'checks':checks,'binary_sha256':{n:hashlib.sha256((r/f'bin/focus-{n}').read_bytes()).hexdigest() for n in ['slow','base','restore','nosync','both']}},indent=2)+'\n')
print('Two-word sync control and poison checks passed; all timed addresses match',flush=True)
