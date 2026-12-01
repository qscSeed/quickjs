import hashlib,json,re,shutil,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
out=ROOT/'.obj-builtin-v2/profile-accepted';out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT/'tools/asmgen'))
from objectfile import ObjectFile,fix_root_cfi
from audit import audit_object
base=ROOT/'.obj-builtin-v2/tos'
ir=(base/'gen/handlers.ll').read_text()
locations={m[1]:int(m[2]) for m in re.finditer(r'!(\d+) = !DILocation\(line: (\d+)',ir)}
labels=[]
def counter(n):
    return [f'    %profile_ptr_{n} = getelementptr [128 x i64], ptr @__profc_builtin_exit_counts, i64 0, i64 {n}',
        f'    %profile_old_{n} = load volatile i64, ptr %profile_ptr_{n}, align 8',
        f'    %profile_new_{n} = add i64 %profile_old_{n}, 1',
        f'    store volatile i64 %profile_new_{n}, ptr %profile_ptr_{n}, align 8']
def instrument(m):
    lines=m[0].splitlines();extra=[];result=[]
    for line in lines[:-1]:
        branch=re.search(r'^    br i1 .*label %(b\d+_builtin_slow)',line)
        if branch:
            target=branch[1];n=len(labels)
            md=re.search(r'!dbg !(\d+)',line)
            labels.append({'builtin':m[1],'kind':'guard','line':locations.get(md[1]) if md else None,'branch':line.strip()})
            line=line.replace('label %'+target,'label %profile_exit_'+str(n))
            extra+=['profile_exit_'+str(n)+':',*counter(n),'    br label %'+target]
        if 'call void asm sideeffect' in line and '\\0Abr x7' in line:
            n=len(labels);labels.append({'builtin':m[1],'kind':'success'});result+=counter(n)
        result.append(line)
    return '\n'.join(result+extra+['}'])
ir,n=re.subn(r'^define hidden void @qjs_bc_resume_native_builtin_(char_code_at|char_code_at_general|imul|sqrt|push|push_variadic)\(.*?^}',instrument,ir,flags=re.M|re.S)
assert n==6 and len(labels)<128
ir+='\n@__profc_builtin_exit_counts = hidden global [128 x i64] zeroinitializer, align 8\n'
(out/'handlers.ll').write_text(ir)
(out/'labels.json').write_text(json.dumps(labels,indent=2)+'\n')
def run(*args):subprocess.run(list(map(str,args)),cwd=ROOT,check=True)
run('clang','-O3','-Wno-override-module','-mllvm','-enable-machine-outliner=never','-x','ir','-c',out/'handlers.ll','-o',out/'handlers.o')
obj=ObjectFile((out/'handlers.o').read_bytes());contract=json.loads((ROOT/'tools/asmgen/contract.json').read_text());manifest=json.loads((base/'gen/manifest.json').read_text())
cfi=fix_root_cfi(obj,len(manifest['functions']),contract['handler_abi']['root_frame']);(out/'handlers.o').write_bytes(obj.data)
audit=audit_object(out/'handlers.o',manifest['functions'],subprocess.check_output(['xcrun','--find','llvm-objdump'],text=True).strip(),True)
(out/'audit.json').write_text(json.dumps({'cfi':cfi,'audit':audit},indent=2)+'\n')
source=(ROOT/'quickjs.c').read_text()
for name in ROOT.glob('quickjs-asm-*.inc'):shutil.copy2(name,out/name.name)
source+='\nextern uint64_t __profc_builtin_exit_counts[128];\n__attribute__((destructor)) static void dump_builtin_exits(void) {\n'
source+=f'for(int i=0;i<{len(labels)};i++) fprintf(stderr,"BUILTIN_EXIT %d %llu\\n",i,(unsigned long long)__profc_builtin_exit_counts[i]);\n'
source+='for(int i=1;i<=4;i++) fprintf(stderr,"BUILTIN_C %d %u\\n",i,js_asm_test_builtin_misses[i]);\n'
source+='fprintf(stderr,"BUILTIN_GROWS %u\\n",js_asm_test_builtin_grows);\n}\n'
(out/'quickjs.c').write_text(source)
flags=['-O2','-g','-I'+str(ROOT),'-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE','-DCONFIG_ASM_CALL_TEST']
run('clang',*flags,'-c',out/'quickjs.c','-o',out/'quickjs.o')
shutil.copy2(base/'libquickjs.a',out/'libquickjs.a')
run('ar','r',out/'libquickjs.a',out/'quickjs.o',out/'handlers.o')
run('clang','-O2','-I.',ROOT/'tools/octane-bytecode.c',out/'libquickjs.a','-lm','-lpthread','-ldl','-o',out/'runner')
with (out/'full.log').open('w') as f:
    subprocess.run([str(out/'runner'),'--run',str(ROOT.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode')],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,check=True)
log=(out/'full.log').read_text()
for m in re.finditer(r'^BUILTIN_EXIT (\d+) (\d+)$',log,re.M):labels[int(m[1])]['count']=int(m[2])
print(json.dumps(labels,indent=2),flush=True)
(out/'results.json').write_text(json.dumps({'guards':labels,'C_misses':dict(re.findall(r'^BUILTIN_C (\d+) (\d+)$',log,re.M))},indent=2)+'\n')
