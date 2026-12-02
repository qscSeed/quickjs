from pathlib import Path
import subprocess,tarfile,io,shutil,json,re,hashlib
R=Path.cwd();O=R/'.obj-cache-cause/array-types';O.mkdir(parents=True,exist_ok=True);P=R.parent/'quickjs-llvm-ic';M=R.parent/'quickjs-llvm-ic-metadata/.obj-ic-metadata';B=R.parent/'quickjs-llvm-builtins/.obj-validation-fixed'
fields=['named_miss','named_get_object','named_get_primitive','named_set','keyed_get','keyed_set','length','getter','transition','feedback_allocations','gc_calls','gc_ns','gc_bytes_before','gc_bytes_after','add_property','resize_properties','key_get_object_int','key_get_object_float','key_get_object_string','key_get_object_other','key_get_array_int','key_get_array_other','key_get_other','key_set_object_int','key_set_object_float','key_set_object_string','key_set_object_other','key_set_array_int','key_set_array_other','key_set_other','key_record_load_own','key_record_store_own','key_record_proto','key_record_fallback','array_get_fast','array_get_nonfast','array_get_negative','array_get_own_data','array_get_own_special','array_get_absent','array_set_fast','array_set_nonfast','array_set_negative','array_set_own_data','array_set_own_special','array_set_absent']
header='#include <time.h>\nstatic struct {\n'+''.join('uint64_t '+f+';\n' for f in fields)+'} cause,cause_setup;\nstatic uint64_t cause_now(void){struct timespec t;if(clock_gettime(CLOCK_MONOTONIC,&t))abort();return (uint64_t)t.tv_sec*1000000000+t.tv_nsec;}\nvoid qjs_ic_work_checkpoint(void){cause_setup=cause;}\nvoid qjs_ic_work_dump(void){\n'
for phase in ['setup','suite']:
 header+='fprintf(stderr,"CAUSE {\\"phase\\":\\"'+phase+'\\"'+''.join(',\\"'+f+'\\":%llu' for f in fields)+'}\\n"'+''.join(',(unsigned long long)('+('cause_setup.'+f if phase=='setup' else 'cause.'+f+'-cause_setup.'+f)+')' for f in fields)+');\n'
header+='}\n'
def at(s,name,code,optional=False):
 matches=list(re.finditer(r'(?m)^\w[^;{}]*?\b'+re.escape(name)+r'\([^;{}]*?\)\s*\n\{',s))
 if optional and not matches:return s,False
 assert len(matches)==1,(name,len(matches));m=matches[0];i=m.end();return s[:i]+'\n'+code+'\n'+s[i:],True
rows=[];manifests=[]
for label,commit,lib in [('parent','af66ace',M/'tos/libquickjs.a')]:
 D=O/label;S=D/'source';S.mkdir(parents=True,exist_ok=True);files=[f for f in subprocess.check_output(['git','ls-tree','--name-only',commit],text=True).splitlines() if Path(f).suffix in ['.c','.h','.inc']];data=subprocess.check_output(['git','archive',commit,'--',*files]);tarfile.open(fileobj=io.BytesIO(data)).extractall(S,filter='data')
 p=S/'quickjs.c';s=p.read_text();i=s.index('struct JSRuntime {');s=s[:i]+header+s[i:];s,_=at(s,'JS_RunGCInternal','uint64_t cause_gc_start=cause_now();cause.gc_calls++;cause.gc_bytes_before+=rt->malloc_ctx.malloc_state.malloc_size;')
 # The first column-zero closing brace after the definition is its function end.
 m=list(re.finditer(r'(?m)^static void JS_RunGCInternal\([^;{}]*\)\s*\n\{',s));assert len(m)==1
 i=s.index('\n}',m[0].end());s=s[:i]+'\n    cause.gc_ns+=cause_now()-cause_gc_start;cause.gc_bytes_after+=rt->malloc_ctx.malloc_state.malloc_size;'+s[i:]
 s,_=at(s,'add_property','cause.add_property++;');s,_=at(s,'resize_properties','cause.resize_properties++;');p.write_text(s)
 p=S/'quickjs-asm-properties-runtime.inc';s=p.read_text();present={}
 for name,code in [('js_asm_ic_named_miss','cause.named_miss++;'),('js_asm_ic_set','cause.named_set++;'),('js_asm_rt_get','if(JS_IsObject(receiver))cause.named_get_object++;else cause.named_get_primitive++;'),('js_asm_rt_set','cause.named_set++;'),('js_asm_rt_get_key','cause.keyed_get++;\n    if(JS_IsObject(obj)&&JS_VALUE_GET_OBJ(obj)->class_id==JS_CLASS_OBJECT){\n        int kt=JS_VALUE_GET_TAG(key);\n        if(kt==JS_TAG_INT)cause.key_get_object_int++;\n        else if(kt==JS_TAG_FLOAT64)cause.key_get_object_float++;\n        else if(kt==JS_TAG_STRING||kt==JS_TAG_STRING_ROPE)cause.key_get_object_string++;\n        else cause.key_get_object_other++;\n    }else if(JS_IsObject(obj)&&JS_VALUE_GET_OBJ(obj)->class_id==JS_CLASS_ARRAY){\n        if(JS_VALUE_GET_TAG(key)==JS_TAG_INT){cause.key_get_array_int++;JSObject *aobj=JS_VALUE_GET_OBJ(obj);if(aobj->fast_array)cause.array_get_fast++;else cause.array_get_nonfast++;int32_t idx=JS_VALUE_GET_INT(key);if(idx<0)cause.array_get_negative++;else{JSProperty *pv;JSShapeProperty *pr=find_own_property(&pv,aobj,__JS_AtomFromUInt32((uint32_t)idx));if(!pr)cause.array_get_absent++;else if(!(pr->flags & JS_PROP_TMASK))cause.array_get_own_data++;else cause.array_get_own_special++;}}else cause.key_get_array_other++;\n    }else cause.key_get_other++;'),('js_asm_rt_set_key','cause.keyed_set++;\n    if(JS_IsObject(obj)&&JS_VALUE_GET_OBJ(obj)->class_id==JS_CLASS_OBJECT){\n        int kt=JS_VALUE_GET_TAG(key);\n        if(kt==JS_TAG_INT)cause.key_set_object_int++;\n        else if(kt==JS_TAG_FLOAT64)cause.key_set_object_float++;\n        else if(kt==JS_TAG_STRING||kt==JS_TAG_STRING_ROPE)cause.key_set_object_string++;\n        else cause.key_set_object_other++;\n    }else if(JS_IsObject(obj)&&JS_VALUE_GET_OBJ(obj)->class_id==JS_CLASS_ARRAY){\n        if(JS_VALUE_GET_TAG(key)==JS_TAG_INT){cause.key_set_array_int++;JSObject *aobj=JS_VALUE_GET_OBJ(obj);if(aobj->fast_array)cause.array_set_fast++;else cause.array_set_nonfast++;int32_t idx=JS_VALUE_GET_INT(key);if(idx<0)cause.array_set_negative++;else{JSProperty *pv;JSShapeProperty *pr=find_own_property(&pv,aobj,__JS_AtomFromUInt32((uint32_t)idx));if(!pr)cause.array_set_absent++;else if((pr->flags & (JS_PROP_TMASK | JS_PROP_LENGTH | JS_PROP_WRITABLE)) == JS_PROP_WRITABLE)cause.array_set_own_data++;else cause.array_set_own_special++;}}else cause.key_set_array_other++;\n    }else cause.key_set_other++;'),('js_asm_rt_length','cause.length++;'),('js_asm_rt_call_getter','cause.getter++;'),('js_asm_store_transition','cause.transition++;')]:s,present[name]=at(s,name,code,True)
 p.write_text(s)
 p=S/'quickjs-ic-runtime.inc'
 if p.exists():
  s=p.read_text();a='    feedback->slot_count = count;';assert s.count(a)==1;s=s.replace(a,'    cause.feedback_allocations++;\n'+a)
  i=s.index('static __maybe_unused void js_ic_record(');j=s.index('static __maybe_unused void js_ic_named_record(',i);part=s[i:j];a='    js_ic_feedback_record(rt, slot, &handler);';assert part.count(a)==1
  part=part.replace(a,'''    if(keyed){
        if(handler.kind==JS_IC_LOAD_FIELD)cause.key_record_load_own++;
        else if(handler.kind==JS_IC_STORE_FIELD)cause.key_record_store_own++;
        else if(handler.kind==JS_IC_FALLBACK)cause.key_record_fallback++;
        else cause.key_record_proto++;
    }
'''+a);s=s[:i]+part+s[j:];p.write_text(s)
 flags=['-O2','-g','-Wall','-Werror','-I'+str(S),'-I.','-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE']
 subprocess.run(['clang',*flags,'-c',str(S/'quickjs.c'),'-o',str(D/'quickjs.o')],check=True);shutil.copy2(lib,D/'libquickjs.a');subprocess.run(['ar','r',str(D/'libquickjs.a'),str(D/'quickjs.o')],check=True);subprocess.run(['clang',str(P/'.obj-ic-shape-work/fixed-driver.o'),str(D/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(D/'fixed-octane')],check=True)
 manifests.append(dict(label=label,commit=commit,hooks_present=present,source_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in S.iterdir() if p.is_file()},binary_sha256=hashlib.sha256((D/'fixed-octane').read_bytes()).hexdigest()));(O/'manifest.json').write_text(json.dumps(manifests,indent=2)+'\n')
 inputs=R.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode' if label=='baseline' else M/'plain/bytecode'
 for suite in ['Crypto','Typescript']:
  command=[str(D/'fixed-octane'),'--run',str(inputs),'--suite',suite];p=subprocess.run(command,capture_output=True,text=True,timeout=180);(D/(suite+'.log')).write_text(p.stdout+p.stderr);assert p.returncode==0 and 'bytecode_files_loaded=21 source_files_loaded=0' in p.stderr,p.stdout+p.stderr;phases=[json.loads(l[6:]) for l in p.stderr.splitlines() if l.startswith('CAUSE ')];assert len(phases)==2
  rows.append(dict(label=label,suite=suite,command=command,phases=phases));(O/'results.json').write_text(json.dumps(rows,indent=2)+'\n');print('CAUSE',label,suite,phases[1],flush=True)
print('CACHED C-BOUNDARY/GC INVENTORY COMPLETE',flush=True)
