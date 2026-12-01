from pathlib import Path
import subprocess,shutil,os
R=Path.cwd();O=R/'.obj-ic-mega-v2';D=O/'diagnostic'
extra=r'''
typedef struct ICDiagnostic {
    uintptr_t proto;
    uint64_t proto_id, calls, mega, empty, data_proto, last_id, changed, repeated, increasing, nonincreasing;
} ICDiagnostic;
static ICDiagnostic ic_diagnostic[64];
static JSAtom ic_diagnostic_initialize;
static uint64_t ic_diagnostic_load_misses, ic_diagnostic_init_misses;
static void js_ic_diagnostic(JSRuntime *rt, JSICFeedbackSlot *slot, JSObject *root,
                             JSAtom key, BOOL store, unsigned kind)
{
    if (store) return;
    ic_diagnostic_load_misses++;
    if (!ic_diagnostic_initialize) {
        char buf[64];
        if (!strcmp(JS_AtomGetStrRT(rt,buf,sizeof(buf),key),"initialize"))
            ic_diagnostic_initialize=key;
    }
    if (!ic_diagnostic_initialize || key!=ic_diagnostic_initialize) return;
    ic_diagnostic_init_misses++;
    JSObject *proto=root->shape->proto;
    uint64_t proto_id=proto?proto->shape->ic_shape_id:0;
    for(unsigned i=0;i<64;i++) {
        ICDiagnostic *row=&ic_diagnostic[i];
        if(row->calls&&(row->proto!=(uintptr_t)proto||row->proto_id!=proto_id))continue;
        row->proto=(uintptr_t)proto;row->proto_id=proto_id;
        row->calls++;row->mega+=slot->state==JS_IC_MEGAMORPHIC;
        row->empty+=root->shape->prop_count==0;
        row->data_proto+=kind==JS_IC_LOAD_PROTO_FIELD;
        if(row->last_id) {
            row->increasing+=row->last_id<root->shape->ic_shape_id;
            row->nonincreasing+=row->last_id>=root->shape->ic_shape_id;
            row->changed+=row->last_id!=root->shape->ic_shape_id;
            row->repeated+=row->last_id==root->shape->ic_shape_id;
        }
        row->last_id=root->shape->ic_shape_id;return;
    }
}
static void js_ic_diagnostic_dump(void)
{
    fprintf(stderr,"ICDIAG {\"load_misses\":%llu,\"initialize_misses\":%llu}\n",
        (unsigned long long)ic_diagnostic_load_misses,(unsigned long long)ic_diagnostic_init_misses);
    for(unsigned i=0;i<64;i++) {
        ICDiagnostic *r=&ic_diagnostic[i];if(!r->calls)continue;
        fprintf(stderr,"ICDIAG {\"prototype\":\"%llx\",\"prototype_layout\":%llu,\"calls\":%llu,\"mega\":%llu,\"empty\":%llu,\"data_proto\":%llu,\"changed_ids\":%llu,\"repeated_ids\":%llu,\"increasing_ids\":%llu,\"nonincreasing_ids\":%llu}\n",
            (unsigned long long)r->proto,(unsigned long long)r->proto_id,
            (unsigned long long)r->calls,(unsigned long long)r->mega,(unsigned long long)r->empty,
            (unsigned long long)r->data_proto,(unsigned long long)r->changed,(unsigned long long)r->repeated,
            (unsigned long long)r->increasing,(unsigned long long)r->nonincreasing);
    }
}
'''
s=(R/'quickjs-ic-runtime.inc').read_text();pos=s.index('static void js_ic_mega_free(JSRuntime *rt)');s=s[:pos]+extra+'\n'+s[pos:]
s=s.replace('''static void js_ic_mega_free(JSRuntime *rt)
{
''','''static void js_ic_mega_free(JSRuntime *rt)
{
    js_ic_diagnostic_dump();
''')
s=s.replace('''    js_ic_feedback_record(rt, slot, &handler);
    js_ic_cell_release(rt, handler.validity);''','''    js_ic_diagnostic(rt,slot,object,atom,store,handler.kind);
    js_ic_feedback_record(rt, slot, &handler);
    js_ic_cell_release(rt, handler.validity);''')
(D/'quickjs-ic-runtime.inc').write_text(s);shutil.copy2(R/'quickjs.c',D/'quickjs.c')
flags=['-O2','-g','-Wall','-Werror','-I'+str(R),'-fwrapv','-funsigned-char','-D_GNU_SOURCE','-DCONFIG_VERSION="2026-06-04"','-DCONFIG_TEMPORAL_INTL','-DCONFIG_ASM_AARCH64','-DCONFIG_ASM_TOS_CACHE']
subprocess.run(['clang',*flags,'-c',str(D/'quickjs.c'),'-o',str(D/'quickjs.o')],check=True)
shutil.copy2(O/'tos/libquickjs.a',D/'libquickjs.a');subprocess.run(['ar','r',str(D/'libquickjs.a'),str(D/'quickjs.o')],check=True)
subprocess.run(['clang',str(O/'octane-bytecode.o'),str(D/'libquickjs.a'),'-lm','-lpthread','-ldl','-o',str(D/'octane')],check=True)
with (D/'raytrace.log').open('w') as f:
 subprocess.run([str(D/'octane'),'--run',str(R.parent/'quickjs-ic-bench/arm64-bytecode-20261108/bytecode'),'--suite','RayTrace'],stdout=f,stderr=subprocess.STDOUT,check=True,timeout=180)
import json
rows=[json.loads(l[7:]) for l in (D/'raytrace.log').read_text().splitlines() if l.startswith('ICDIAG ')]
(D/'results.json').write_text(json.dumps(dict(scope='diagnostic only; C cold named-load recording counters, no hit instrumentation or timing claim',rows=rows),indent=2)+'\n');print(json.dumps(rows,indent=2))
