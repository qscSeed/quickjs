from pathlib import Path
import subprocess,hashlib,json,re,time,shutil
R=Path.cwd();O=R/'.obj-ic-shrink/diagnostic';O.mkdir(parents=True,exist_ok=True)
def run(a,**kw):
 print('RUN',' '.join(map(str,a)),flush=True);return subprocess.run(list(map(str,a)),check=True,**kw)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
# Identical fixed-work original workload, no warmup. Original checksum checks remain.
s=(R/'.obj-ic-proto-data-counts/fixed-driver.c').read_text().replace('"../quickjs.h"','"quickjs.h"').replace('"../quickjs-libc.h"','"quickjs-libc.h"')
assert s.count('JS_NewInt32(ctx,2)')==2
s=s.replace('JS_NewInt32(ctx,2)','JS_NewInt32(ctx,64)').replace('fixed iterations=2','fixed iterations=64')
(O/'fixed-driver.c').write_text(s)
run(['clang','-O2','-g','-I.','-c',O/'fixed-driver.c','-o',O/'fixed-driver.o'])
manifest={};phase_names=['variables','labels','stack','materialize','emission','shortening','debug']
prelude='''/* UNSCORED diagnostic copy only: identical fixed-work compiler phases. */
static uint64_t ic_diag_allocs,ic_diag_bytes,ic_diag_reallocs,ic_diag_realloc_bytes;
struct ICCompilePhase { uint64_t calls,ns,allocs,bytes,reallocs,realloc_bytes; };
static struct ICCompilePhase ic_compile_phase[7];
static uint64_t ic_diag_code_bytes,ic_diag_functions;
static uint64_t ic_diag_now(void) {
    struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);
    return (uint64_t)t.tv_sec*UINT64_C(1000000000)+t.tv_nsec;
}
struct ICPhaseStart { uint64_t ns,allocs,bytes,reallocs,realloc_bytes; };
static struct ICPhaseStart ic_diag_start(void) {
    return (struct ICPhaseStart){ic_diag_now(),ic_diag_allocs,ic_diag_bytes,ic_diag_reallocs,ic_diag_realloc_bytes};
}
static void ic_diag_end(int n,struct ICPhaseStart t) {
    struct ICCompilePhase *p=&ic_compile_phase[n];
    p->ns+=ic_diag_now()-t.ns;p->calls++;
    p->allocs+=ic_diag_allocs-t.allocs;p->bytes+=ic_diag_bytes-t.bytes;
    p->reallocs+=ic_diag_reallocs-t.reallocs;p->realloc_bytes+=ic_diag_realloc_bytes-t.realloc_bytes;
}
'''
report='''
    fprintf(stderr,"ICCOMPILE {\\"functions\\":%llu,\\"code_bytes\\":%llu,\\"phases\\":[",(unsigned long long)ic_diag_functions,(unsigned long long)ic_diag_code_bytes);
    for(int n=0;n<7;n++) {
        struct ICCompilePhase *p=&ic_compile_phase[n];
        fprintf(stderr,"%s{\\"calls\\":%llu,\\"ns\\":%llu,\\"allocs\\":%llu,\\"bytes\\":%llu,\\"reallocs\\":%llu,\\"realloc_bytes\\":%llu}",n?",":"",(unsigned long long)p->calls,(unsigned long long)p->ns,(unsigned long long)p->allocs,(unsigned long long)p->bytes,(unsigned long long)p->reallocs,(unsigned long long)p->realloc_bytes);
    }
    fprintf(stderr,"]}\\n");
'''
for variant in ('current','candidate'):
 rev='68a1166' if variant=='original' else '22e0cce'
 source=O/variant/'source';source.mkdir(parents=True,exist_ok=True)
 files=subprocess.check_output(['git','ls-tree','--name-only',rev],text=True).splitlines()
 for name in files:
  if Path(name).suffix in ('.h','.inc','.c'):
   (source/name).write_bytes((R/name).read_bytes() if variant=='candidate' else subprocess.check_output(['git','show',rev+':'+name]))
 if variant=='candidate':shutil.copy2(R/'quickjs-bytecode-shrink.inc',source/'quickjs-bytecode-shrink.inc')
 f=source/'quickjs.c';s=f.read_text();production_sha=sha(f)
 p=s.index('struct JSRuntime {');s=s[:p]+prelude+s[p:]
 for signature,extra in [('void *js_malloc_rt(JSRuntime *rt, size_t size)','    ic_diag_allocs++;ic_diag_bytes+=size;'),('void *js_realloc_rt(JSRuntime *rt, void *ptr, size_t size)','    ic_diag_reallocs++;ic_diag_realloc_bytes+=size;')]:
  needle=signature+'\n{';assert s.count(needle)==1;s=s.replace(needle,needle+'\n'+extra)
 needle='void JS_FreeRuntime(JSRuntime *rt)\n{';assert s.count(needle)==1;s=s.replace(needle,needle+report)
 a=s.index('static JSValue js_create_function(JSContext *ctx, JSFunctionDef *fd)\n{');b=s.index('\nstatic void free_function_bytecode',a);part=s[a:b]
 needle='    if (resolve_variables(ctx, fd))';assert part.count(needle)==1;part=part.replace(needle,'    struct ICPhaseStart diag_t=ic_diag_start();\n'+needle)
 needle='    if (resolve_labels(ctx, fd))';assert part.count(needle)==1;part=part.replace(needle,'    ic_diag_end(0,diag_t);diag_t=ic_diag_start();\n'+needle)
 needle='    if (compute_stack_size(ctx, fd, &stack_size) < 0)';assert part.count(needle)==1;part=part.replace(needle,'    ic_diag_end(1,diag_t);diag_t=ic_diag_start();\n'+needle)
 needle='    if (fd->strip_debug) {';assert needle in part;part=part.replace(needle,'    ic_diag_end(2,diag_t);diag_t=ic_diag_start();\n'+needle,1)
 needle='    return JS_MKPTR(JS_TAG_FUNCTION_BYTECODE, b);';assert part.count(needle)==1;part=part.replace(needle,'    ic_diag_end(3,diag_t);ic_diag_functions++;ic_diag_code_bytes+=b->byte_code_len;\n'+needle)
 s=s[:a]+part+s[b:]
 a=s.index('static __exception int resolve_labels(');b=s.index('\n/* compute the maximum stack',a);part=s[a:b]
 needle='    label_slots = s->label_slots;';assert part.count(needle)==1;part=part.replace(needle,'    struct ICPhaseStart diag_t=ic_diag_start();\n'+needle)
 needle='#if SHORT_OPCODES\n    if (OPTIMIZE) {\n        /* more jump optimizations';assert part.count(needle)==1;part=part.replace(needle,'    ic_diag_end(4,diag_t);diag_t=ic_diag_start();\n'+needle)
 needle='    js_free(ctx, s->label_slots);';assert part.count(needle)==1;part=part.replace(needle,'    ic_diag_end(5,diag_t);\n'+needle)
 needle='    compute_pc2line_info(s);';assert part.count(needle)==1;part=part.replace(needle,'    diag_t=ic_diag_start();\n'+needle+'\n    ic_diag_end(6,diag_t);')
 s=s[:a]+part+s[b:];f.write_text(s)
 for mode in ('plain','tos'):
  D=O/variant/mode;D.mkdir(exist_ok=True)
  flags=['-O2','-g','-Wall','-Werror','-I'+str(source),'-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64']
  if mode=='tos':flags+=['-DCONFIG_ASM_TOS_CACHE']
  run(['clang',*flags,'-c',f,'-o',D/'quickjs.o'])
  if variant=='original':
   # Original link archive from the accepted frozen worktree, not the migrated vector archive.
   base=R.parent/'quickjs-llvm-builtins/.obj-validation-fixed'/mode/'libquickjs.a'
  else:base=R/'.obj-ic-autoinit'/mode/'libquickjs.a'
  assert base.is_file(),base
  shutil.copy2(base,D/'libquickjs.a');run(['ar','r',D/'libquickjs.a',D/'quickjs.o'])
  run(['clang','-rdynamic',O/'fixed-driver.o',D/'libquickjs.a','-lm','-lpthread','-ldl','-o',D/'fixed-octane'])
  manifest[variant+'-'+mode]={'revision':rev,'binary_sha256':sha(D/'fixed-octane'),'production_source_sha256':production_sha,'diagnostic_source_sha256':sha(f),'archive_base':str(base),'archive_base_sha256':sha(base)}
(O/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
rows=[]
orders=[list(manifest),list(reversed(manifest)),list(manifest)[2:]+list(manifest)[:2]]
for rnd,order in enumerate(orders,1):
 for v in order:
  variant,mode=v.split('-');D=O/variant/mode
  bc=R.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode' if variant=='original' else R/'.obj-ic-vector/plain/bytecode'
  command=[D/'fixed-octane','--run',bc,'--suite','CodeLoad']
  t=time.monotonic();p=run(command,capture_output=True,text=True,timeout=180)
  (D/f'{rnd}-codeload.log').write_text(p.stdout+p.stderr)
  lines=[json.loads(line.removeprefix('ICCOMPILE ')) for line in p.stderr.splitlines() if line.startswith('ICCOMPILE ')]
  assert len(lines)==1 and 'CodeLoad:' in p.stdout and 'bytecode_files_loaded=21 source_files_loaded=0' in p.stderr,p.stdout+p.stderr
  d=lines[0];d['phases']=dict(zip(phase_names,d['phases']))
  rows.append({'round':rnd,'variant':v,'command':list(map(str,command)),'counters':d,'process_seconds':time.monotonic()-t,'unscored':True})
  print('RESULT',rnd,v,json.dumps(d),flush=True)
  (O/'results.json').write_text(json.dumps({'scope':'UNSCORED diagnostic clocks and counts; fixed 64 iterations, original checks, no warmup','manifest':manifest,'samples':rows},indent=2)+'\n')
print('ALL DIAGNOSTICS PASS',flush=True)
