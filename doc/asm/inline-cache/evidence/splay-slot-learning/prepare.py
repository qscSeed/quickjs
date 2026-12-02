from pathlib import Path
import shutil,subprocess,json,hashlib
R=Path.cwd();O=R/'.obj-ic-slot-learning';S=O/'source';S.mkdir(exist_ok=True)
for p in R.iterdir():
 if p.is_file() and p.suffix in ('.c','.h','.inc'):shutil.copy2(p,S/p.name)
p=S/'quickjs-ic-runtime.inc';s=p.read_text();start=s.index('static __maybe_unused void js_ic_feedback_record(');s=s[:start]+s[start:].replace('js_ic_feedback_record(', 'js_ic_feedback_record_base(',1)
insert=s.index('static void js_ic_feedback_free(')
hook=r'''
/* Unscored diagnostic, fixed storage, no changes to VM layouts/handlers. */
static struct SlotLearn {
 JSICFeedbackSlot *slot; unsigned active; uint32_t pc; char name[128], key[128];
 uint64_t calls,normal,transition,same_guard,valid_same,invalid_same,new_guard;
 uint64_t states[5],changes[5][5], kinds[8],unique[256]; unsigned unique_n,overflow;
 struct {uint64_t shape;unsigned before,after,count,kind,existing,valid;} events[64];unsigned event_n;
} slotlearn[8192];
static unsigned slotlearn_n;static int slotlearn_enabled;
void qjs_slot_checkpoint(void){slotlearn_enabled=1;}
static void slotlearn_name(JSRuntime *rt,JSAtom atom,char *out,int size){
 char buf[128];snprintf(out,size,"%s",JS_AtomGetStrRT(rt,buf,sizeof(buf),atom));
 for(char *c=out;*c;c++)if(*c=='"'||*c=='\\'||(unsigned char)*c<32)*c='_';
}
static void js_ic_feedback_record_diag(JSRuntime *rt,JSICFeedbackSlot *slot,
 const JSICHandler *handler,JSFunctionBytecode *b,uint32_t pc,int transition){
 if(!slotlearn_enabled){js_ic_feedback_record_base(rt,slot,handler);return;}
 unsigned j;for(j=0;j<slotlearn_n;j++)if(slotlearn[j].active&&slotlearn[j].slot==slot)break;
 if(j==slotlearn_n){if(slotlearn_n==8192)abort();slotlearn_n++;slotlearn[j].slot=slot;slotlearn[j].active=1;slotlearn[j].pc=pc;slotlearn_name(rt,b->func_name,slotlearn[j].name,128);slotlearn_name(rt,handler->key,slotlearn[j].key,128);}
 struct SlotLearn *r=&slotlearn[j];unsigned before=slot->state,existing=0,valid=0;
 if(before==JS_IC_MONOMORPHIC&&js_ic_handler_same_guard(&slot->monomorphic,handler)){existing=1;valid=!slot->monomorphic.validity||slot->monomorphic.validity->valid;}
 if(before==JS_IC_POLYMORPHIC)for(unsigned k=0;k<slot->count;k++)if(js_ic_handler_same_guard(&slot->polymorphic[k],handler)){existing=1;valid=!slot->polymorphic[k].validity||slot->polymorphic[k].validity->valid;}
 r->calls++;r->normal+=!transition;r->transition+=transition;r->states[before]++;r->kinds[handler->kind]++;
 r->same_guard+=existing;r->valid_same+=existing&&valid;r->invalid_same+=existing&&!valid;r->new_guard+=!existing;
 unsigned k;for(k=0;k<r->unique_n;k++)if(r->unique[k]==handler->shape_id)break;
 if(k==r->unique_n){if(k<256)r->unique[r->unique_n++]=handler->shape_id;else r->overflow++;}
 js_ic_feedback_record_base(rt,slot,handler);r->changes[before][slot->state]++;
 if(r->event_n<64){unsigned e=r->event_n++;r->events[e].shape=handler->shape_id;r->events[e].before=before;r->events[e].after=slot->state;r->events[e].count=slot->count;r->events[e].kind=handler->kind;r->events[e].existing=existing;r->events[e].valid=valid;}
}
void qjs_slot_dump(void){
 for(unsigned j=0;j<slotlearn_n;j++){
 struct SlotLearn *r=&slotlearn[j];
 fprintf(stderr,"ICSLOT {\"id\":%u,\"name\":\"%s\",\"key\":\"%s\",\"pc\":%u,\"calls\":%llu,\"normal\":%llu,\"transition\":%llu,\"same_guard\":%llu,\"valid_same\":%llu,\"invalid_same\":%llu,\"new_guard\":%llu,\"unique_cap256\":%u,\"overflow\":%u,\"states\":[",j,r->name,r->key,r->pc,(unsigned long long)r->calls,(unsigned long long)r->normal,(unsigned long long)r->transition,(unsigned long long)r->same_guard,(unsigned long long)r->valid_same,(unsigned long long)r->invalid_same,(unsigned long long)r->new_guard,r->unique_n,r->overflow);
 for(unsigned i=0;i<5;i++)fprintf(stderr,"%s%llu",i?",":"",(unsigned long long)r->states[i]);fprintf(stderr,"],\"changes\":[");
 for(unsigned i=0;i<25;i++)fprintf(stderr,"%s%llu",i?",":"",(unsigned long long)r->changes[i/5][i%5]);fprintf(stderr,"],\"kinds\":[");
 for(unsigned i=0;i<8;i++)fprintf(stderr,"%s%llu",i?",":"",(unsigned long long)r->kinds[i]);fprintf(stderr,"],\"events\":[");
 for(unsigned e=0;e<r->event_n;e++)fprintf(stderr,"%s[%llu,%u,%u,%u,%u,%u,%u]",e?",":"",(unsigned long long)r->events[e].shape,r->events[e].before,r->events[e].after,r->events[e].count,r->events[e].kind,r->events[e].existing,r->events[e].valid);fprintf(stderr,"]}\n");
 }
}
'''
s=s[:insert]+hook+s[insert:]
s=s.replace('js_ic_feedback_record(rt, slot, &handler);','js_ic_feedback_record_diag(rt, slot, &handler,b,pc_offset,0);').replace('js_ic_feedback_record(ctx->rt, slot, &handler);','js_ic_feedback_record_diag(ctx->rt, slot, &handler,b,observation->pc_offset,1);')
needle='    for (i = 0; i < feedback->slot_count; i++)\n        js_ic_feedback_clear_slot(rt, &feedback->slots[i]);'
assert needle in s
s=s.replace(needle,'    for(unsigned j=0;j<slotlearn_n;j++)if(slotlearn[j].active)\n        for(unsigned k=0;k<feedback->slot_count;k++)if(slotlearn[j].slot==&feedback->slots[k])slotlearn[j].active=0;\n'+needle)
p.write_text(s)
s=(R/'.obj-ic-suite-inventory/fixed-driver.c').read_text().replace('#include "../quickjs.h"','#include "quickjs.h"').replace('#include "../quickjs-libc.h"','#include "quickjs-libc.h"')
s=s.replace('static const char *const files[]','extern void qjs_slot_checkpoint(void);\nextern void qjs_slot_dump(void);\nstatic const char *const files[]').replace('    JSValue config=','    qjs_slot_checkpoint();\n    JSValue config=',1).replace('    JS_FreeContext(ctx);\n    js_std_free_handlers(rt);','    qjs_slot_dump();\n    JS_FreeContext(ctx);\n    js_std_free_handlers(rt);')
(O/'fixed-driver.c').write_text(s)
(O/'source-before.json').write_text(json.dumps({str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in R.glob('quickjs*') if p.is_file() and p.suffix in ('.c','.h','.inc')},indent=2))
