from pathlib import Path
import subprocess,shutil,json,re,hashlib
root=Path('/Users/wangyimin/workspace/meituan/quickjs');r=root.parent/'quickjs-ic-bench/arm64-ras-js-calls-20261108';b=r/'bin';b.mkdir(parents=True,exist_ok=True)
old=r.parent/'arm64-closed-js-calls-20261108'
for name in ['focus-c','focus-before']:shutil.copy2(old/'bin'/name,b/name)
shutil.copy2(root/'libquickjs.a',b/'libquickjs-ras.a')
for name,source in [('focus-asm',root/'tools/octane-focus.c'),('octane-asm',root/'tools/octane-bytecode.c'),('methodedge-asm',r.parent/'arm64-gap-validation-20261108/source/tools/octane-methodedge.c')]:
 subprocess.run(['clang','-O2','-g',str(source),str(b/'libquickjs-ras.a'),'-lm','-lpthread','-ldl','-o',str(b/name)],check=True)
entry=(root/'quickjs-asm-aarch64.S').read_text();calls=(root/'quickjs-asm-calls.S.inc').read_text();objects={'asm':root/'.obj-arm64/quickjs-asm-aarch64.o'}
for name in ['slow','br']:
 v=r/name;v.mkdir(exist_ok=True)
 if name=='slow':
  needle='Ljs_call_enter:\n    ldr x9, [x1, #JS_ASM_OBJECT_B]';assert needle in calls
  s=calls.replace(needle,'Ljs_call_enter:\n    b Ljs_call_slow',1)
 else:
  assert calls.count('    ret x17')==1
  s=calls.replace('    ret x17','    br x17',1)
 (v/'calls.S.inc').write_text(s);(v/'entry.S').write_text(entry.replace('#include "quickjs-asm-calls.S.inc"',f'#include "{v}/calls.S.inc"'))
 obj=v/'quickjs-asm-aarch64.o';subprocess.run(['clang','-g','-I'+str(root),'-DCONFIG_ASM_AARCH64','-c',str(v/'entry.S'),'-o',str(obj)],check=True);objects[name]=obj
 lib=v/'libquickjs.a';shutil.copy2(b/'libquickjs-ras.a',lib);subprocess.run(['ar','rcs',str(lib),str(obj)],check=True)
 subprocess.run(['clang','-O2','-g',str(root/'tools/octane-focus.c'),str(lib),'-lm','-lpthread','-ldl','-o',str(b/f'focus-{name}')],check=True)
# All alternative objects differ in exactly one fixed-width instruction word.
def words(obj):
 p=subprocess.run(['/Library/Developer/CommandLineTools/usr/bin/llvm-objdump','-s','--section=__text',str(obj)],capture_output=True,text=True,check=True)
 return [x for l in p.stdout.splitlines() if re.match(r'^\s*[0-9a-f]{4,} ',l) for x in l.split()[1:5]]
a=words(objects['asm']);changes={}
for name in ['slow','br']:
 z=words(objects[name]);assert len(a)==len(z)
 d=[i for i,(x,y) in enumerate(zip(a,z)) if x!=y];assert len(d)==1,(name,d);changes[name]=d
wanted={'_JS_CallInternal','_js_asm_run','_qjs_asm_handler_get_field','_qjs_asm_handler_if_false8','_qjs_asm_handler_call_method'}
def syms(p):return {m[2]:m[1] for m in re.finditer(r'^([0-9a-f]+) [tT] (\S+)$',subprocess.check_output(['nm','-n',str(p)],text=True),re.M) if m[2] in wanted}
symbols={name:syms(b/f'focus-{name}') for name in ['asm','slow','br']};assert symbols['asm']==symbols['slow']==symbols['br']
(r/'controls.json').write_text(json.dumps({'symbols':symbols,'text_words':len(a),'changed_words':changes,'definitions':{'asm':'private ABI BL/RET, no C ordinary call','br':'same BL entry; one RET x17 changed to BR x17','slow':'same ABI/layout; ordinary callees use C entry'},'binary_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in b.iterdir() if p.is_file()}},indent=2)+'\n')
print('BL/RET, BR and C controls frozen; one instruction differs in each control',flush=True)
