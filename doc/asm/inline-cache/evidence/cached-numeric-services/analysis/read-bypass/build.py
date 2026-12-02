from pathlib import Path
import shutil,subprocess,json,hashlib
R=Path.cwd();O=R/'.obj-cache-cause/read-bypass';S=O/'source';M=R.parent/'quickjs-llvm-ic-metadata/.obj-ic-metadata';P=R.parent/'quickjs-llvm-ic'
S.mkdir(exist_ok=True)
for p in R.iterdir():
 if p.is_file() and p.suffix in ['.c','.h','.inc']:shutil.copy2(p,S/p.name)
shutil.copytree(R/'tools/asmgen',S/'tools/asmgen',dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__'))
p=S/'tools/asmgen/feedback_ir.py';s=p.read_text();i=s.index('def field_entry(spec,C):');j=s.index('\ndef probe(',i)
s=s[:i]+'''def field_entry(spec,C):
    # Diagnostic ablation only. Preserve operand consumption and the existing
    # original IR lookup; no dynamic production flag or ABI change.
    from ir import Builder
    g=Builder(spec)
    atom=g.emit('atom',I32)
    g.emit('feedback_index',I32)
    g.end('field_extended',atom)
    return g.build()

''' +s[j:];p.write_text(s)
cmd=['python3',str(S/'tools/asmgen/generate.py'),'--check','--output-dir',str(O/'gen'),'--tos'];subprocess.run(cmd,cwd=S,check=True)
for name,lib in [('production',M/'tos/libquickjs.a'),('diagnostic',R/'.obj-cache-cause/bridges/parent/libquickjs.a')]:
 D=O/name;D.mkdir(exist_ok=True);shutil.copy2(lib,D/'libquickjs.a');subprocess.run(['ar','r',str(D/'libquickjs.a'),str(O/'gen/handlers.o')],check=True)
 if name=='production':
  for test in ['test_asm_raw','test_asm_refcount']:
   flags=['-O2','-g','-Wall','-Werror','-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE'];subprocess.run(['clang',*flags,'tests/'+test+'.c',str(D/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(D/test)],check=True);subprocess.run([str(D/test)],check=True)
 else:
  subprocess.run(['clang',str(P/'.obj-ic-shape-work/fixed-driver.o'),str(D/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(D/'fixed-octane')],check=True)
  rows=[]
  for suite in ['Typescript','Splay','CodeLoad','Gameboy','Richards','DeltaBlue','Crypto']:
   p=subprocess.run([str(D/'fixed-octane'),'--run',str(M/'plain/bytecode'),'--suite',suite],capture_output=True,text=True,timeout=180);(D/(suite+'.log')).write_text(p.stdout+p.stderr);assert p.returncode==0,p.stdout+p.stderr;phases=[json.loads(l[6:]) for l in p.stderr.splitlines() if l.startswith('CAUSE ')];assert len(phases)==2;rows.append(dict(variant='read-bypass',suite=suite,phases=phases));print('BYPASS COUNTS',suite,phases[1],flush=True)
  (D/'counts.json').write_text(json.dumps(rows,indent=2)+'\n')
(O/'build.json').write_text(json.dumps(dict(kind='diagnostic-only named-load IC ablation',changed_generator='field_entry: decode same operands then existing field_extended IR',runtime_commit='af66ace',handler_sha256=hashlib.sha256((O/'gen/handlers.o').read_bytes()).hexdigest(),libraries={x:hashlib.sha256((O/x/'libquickjs.a').read_bytes()).hexdigest() for x in ['production','diagnostic']}),indent=2)+'\n');print('READ BYPASS BUILD / SEMANTIC SMOKE / COUNTS PASS',flush=True)
