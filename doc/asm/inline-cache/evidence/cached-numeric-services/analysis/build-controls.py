from pathlib import Path
import shutil,subprocess,json,hashlib
R=Path.cwd();O=R/'.obj-cache-cause';M=R.parent/'quickjs-llvm-ic-metadata/.obj-ic-metadata';W=M.parent
for name in ['store-bypass','index-skip']:
 D=O/name;S=D/'source';S.mkdir(parents=True,exist_ok=True)
 for p in W.iterdir():
  if p.is_file() and p.suffix in ['.c','.h','.inc']:shutil.copy2(p,S/p.name)
 shutil.copytree(W/'tools/asmgen',S/'tools/asmgen',dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__'))
 if name=='store-bypass':
  p=S/'tools/asmgen/heap_ir.py';s=p.read_text();i=s.index("        fallback=g.block('ic_original_store')");j=s.index('        shape=g.load_field',i);s=s[:i]+s[j:];p.write_text(s)
  p=S/'quickjs-asm-properties-runtime.inc';s=p.read_text();i=s.index('int js_asm_ic_set(');j=s.index('\n}',i)+2;header=s[i:s.index('\n{',i)+2];s=s[:i]+header+'''
    s->sf->cur_pc = s->pc;
    return JS_SetPropertyInternal(s->b->realm, obj, atom, value, receiver, JS_PROP_THROW_STRICT);
}'''+s[j:];p.write_text(s)
 else:
  p=S/'tools/asmgen/backend.py';s=p.read_text();a="        if op=='feedback_index':\n            self.asm_u32(lhs,address=True);return";assert s.count(a)==1;s=s.replace(a,"""        if op=='feedback_index':
            if self.p.entry_abi=='stack' and self.spec.name in ('get_array_el','get_array_el2','get_array_el3','put_array_el'):
                # Diagnostic control: the entry never uses the decoded value;
                # keyed normalization reloads its operand from PC minus four.
                assert not any(i.result in x.args for b in self.p.blocks for x in b.instructions)
                assert not any(i.result in b.terminator.args for b in self.p.blocks)
                self.out('call void asm sideeffect "add x20, x20, #4", "~{memory}"()')
                self.assign(lhs,'add i32 0, 0');return
            self.asm_u32(lhs,address=True);return""");p.write_text(s)
 with (D/'build.log').open('w') as log:
  def run(c):print('RUN',*map(str,c),file=log,flush=True);subprocess.run(list(map(str,c)),cwd=S,stdout=log,stderr=subprocess.STDOUT,check=True)
  run(['python3',S/'tools/asmgen/generate.py','--check','--output-dir',D/'gen','--tos'])
  shutil.copy2(M/'tos/libquickjs.a',D/'libquickjs.a');run(['ar','r',D/'libquickjs.a',D/'gen/handlers.o'])
  flags=['-O2','-g','-Wall','-Werror','-I'+str(S),'-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE']
  if name=='store-bypass':
   run(['clang',*flags,'-c',S/'quickjs.c','-o',D/'quickjs.o']);run(['ar','r',D/'libquickjs.a',D/'quickjs.o'])
  (S/'tests').mkdir(exist_ok=True)
  for p in (R/'tests').iterdir():
   if p.is_file() and p.suffix in ['.c','.h']:shutil.copy2(p,S/'tests'/p.name)
  for t in ['test_asm_raw','test_asm_refcount']:
   run(['clang',*flags,S/'tests'/(t+'.c'),D/'libquickjs.a','-lm','-lpthread','-ldl','-o',D/t]);run([D/t])
 (D/'manifest.json').write_text(json.dumps(dict(control=name,scope='diagnostic only; cached ABI; no production runtime switch',runtime_commit='af66ace',source_sha256={str(p.relative_to(S)):hashlib.sha256(p.read_bytes()).hexdigest() for p in S.rglob('*') if p.is_file() and (p.suffix in ['.c','.h','.inc','.py'] or p.name=='contract.json')},library_sha256=hashlib.sha256((D/'libquickjs.a').read_bytes()).hexdigest()),indent=2)+'\n');print(name,'BUILD / AUDIT / RAW / OWNERSHIP PASS',flush=True)
