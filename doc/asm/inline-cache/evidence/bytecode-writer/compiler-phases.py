from pathlib import Path
import subprocess,json,hashlib,time
R=Path.cwd();O=R/'.obj-ic-vector';D=R/'.obj-ic-writer/diagnostic';D.mkdir(exist_ok=True)
def run(a,**kw):
 print('RUN',' '.join(map(str,a)),flush=True);return subprocess.run(list(map(str,a)),check=True,**kw)
files=subprocess.check_output(['git','ls-tree','--name-only','5fa2996'],text=True).splitlines();files=[f for f in files if f.startswith('quickjs') and Path(f).suffix in ('.h','.inc','.c')]
records=[]
files.append('quickjs-bytecode-writer.inc')
for variant in ['writer']:
 out=D/variant;src=out/'source';src.mkdir(parents=True,exist_ok=True)
 for name in files:
  data=subprocess.check_output(['git','show','5fa2996:'+name]) if variant=='mega' else (R/name).read_bytes()
  (src/name).write_bytes(data)
 p=src/'quickjs.c';s=p.read_text();original=hashlib.sha256(s.encode()).hexdigest()
 idx=s.index('struct JSRuntime {')
 s=s[:idx]+'''/* Diagnostic only: compiler phase clocks; no cache-hit instrumentation. */
static struct { uint64_t calls, total, emission, encoding, shortening, debug, bytes; } ic_compiler;
static uint64_t ic_compiler_now(void) {
    struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);
    return (uint64_t)t.tv_sec*UINT64_C(1000000000)+t.tv_nsec;
}
'''+s[idx:]
 needle='void JS_FreeRuntime(JSRuntime *rt)\n{';assert needle in s
 report='''
    fprintf(stderr,"ICCOMPILER {\\"calls\\":%llu,\\"total_ns\\":%llu,\\"emission_ns\\":%llu,\\"encoding_ns\\":%llu,\\"shortening_ns\\":%llu,\\"debug_ns\\":%llu,\\"code_bytes\\":%llu}\\n",
        (unsigned long long)ic_compiler.calls,(unsigned long long)ic_compiler.total,
        (unsigned long long)ic_compiler.emission,(unsigned long long)ic_compiler.encoding,
        (unsigned long long)ic_compiler.shortening,(unsigned long long)ic_compiler.debug,
        (unsigned long long)ic_compiler.bytes);
'''
 s=s.replace(needle,needle+report,1)
 a=s.index('static __exception int resolve_labels(');z=s.index('\n/* compute the maximum stack',a);chunk=s[a:z]
 needle='    label_slots = s->label_slots;';assert needle in chunk
 chunk=chunk.replace(needle,'''    uint64_t diagnostic_start=ic_compiler_now(), diagnostic_phase;
    ic_compiler.calls++;
'''+needle,1)
 if variant=='vector':
  needle='''    if (js_encode_feedback_slots(ctx, s, &bc_out))
        goto fail;''';assert needle in chunk
  chunk=chunk.replace(needle,'''    diagnostic_phase=ic_compiler_now();
    ic_compiler.emission+=diagnostic_phase-diagnostic_start;
'''+needle+'''
    ic_compiler.encoding+=ic_compiler_now()-diagnostic_phase;''',1)
 needle='''#if SHORT_OPCODES
    if (OPTIMIZE) {
        /* more jump optimizations */''';assert needle in chunk
 before='''    diagnostic_phase=ic_compiler_now();
'''
 if variant!='vector':before+='    ic_compiler.emission+=diagnostic_phase-diagnostic_start;\n'
 chunk=chunk.replace(needle,before+needle,1)
 needle='    js_free(ctx, s->label_slots);';assert needle in chunk
 chunk=chunk.replace(needle,'    ic_compiler.shortening+=ic_compiler_now()-diagnostic_phase;\n'+needle,1)
 needle='    compute_pc2line_info(s);';assert needle in chunk
 chunk=chunk.replace(needle,'''    diagnostic_phase=ic_compiler_now();
'''+needle+'''
    ic_compiler.debug+=ic_compiler_now()-diagnostic_phase;''',1)
 needle='''    return 0;
 fail:''';assert needle in chunk
 chunk=chunk.replace(needle,'''    ic_compiler.total+=ic_compiler_now()-diagnostic_start;
    ic_compiler.bytes+=s->byte_code.size;
'''+needle,1)
 s=s[:a]+chunk+s[z:];p.write_text(s)
 flags=['-O2','-g','-Wall','-Werror','-I'+str(src),'-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE']
 run(['clang',*flags,'-c',p,'-o',out/'quickjs.o'])
 production=R/'.obj-ic-mega-v2/tos/libquickjs.a' if variant=='mega' else O/'tos/libquickjs.a'
 (out/'libquickjs.a').write_bytes(production.read_bytes());run(['ar','r',out/'libquickjs.a',out/'quickjs.o'])
 run(['clang','-rdynamic',O/'octane-bytecode.o',out/'libquickjs.a','-lm','-lpthread','-ldl','-o',out/'octane'])
 bc=R.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode' if variant=='mega' else O/'plain/bytecode'
 command=[out/'octane','--run',bc,'--suite','CodeLoad'];t=time.monotonic();p=run(command,capture_output=True,text=True)
 (out/'codeload.log').write_text(p.stdout+p.stderr)
 rows=[json.loads(line.removeprefix('ICCOMPILER ')) for line in p.stderr.splitlines() if line.startswith('ICCOMPILER ')]
 assert len(rows)==1 and 'CodeLoad:' in p.stdout and 'bytecode_files_loaded=21 source_files_loaded=0' in p.stderr
 rec=dict(variant='writer',production_source_sha256=original,diagnostic_source_sha256=hashlib.sha256(s.encode()).hexdigest(),command=list(map(str,command)),process_seconds=time.monotonic()-t,counters=rows[0],scope='diagnostic compiler phase clocks only; adaptive iteration counts differ; not acceptance timing')
 records.append(rec);print(rec,flush=True);(D/'compiler-phases.json').write_text(json.dumps(records,indent=2)+'\n')
