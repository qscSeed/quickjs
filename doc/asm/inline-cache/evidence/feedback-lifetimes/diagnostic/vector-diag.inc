/* Diagnostic only. Counters occupy unused feedback-slot padding/reserved data. */
_Static_assert(offsetof(JSICFeedbackSlot, reserved) == JS_ASM_IC_SLOT_SIZE - 8, "diagnostic counter offset");
_Static_assert(offsetof(JSFeedbackVector, slots) == JS_ASM_FEEDBACK_SLOTS, "diagnostic vector offset");
typedef struct ICVectorBucket {
    uint64_t vectors, bytes, slots, probes, uninitialized, mono, poly, mega, generic;
} ICVectorBucket;
typedef struct ICVectorGroup {
    uint64_t allocated, allocated_bytes, freed;
    ICVectorBucket buckets[8];
} ICVectorGroup;
static ICVectorGroup ic_vector_groups[2];
static JSRuntime *ic_vector_rt;
static unsigned ic_vector_phase, ic_vector_dumped;
static unsigned ic_vector_bucket(uint64_t probes)
{
    const uint64_t limits[]={0,1,3,7,15,63,255,UINT64_MAX};
    for(unsigned i=0;i<8;i++) if(probes<=limits[i]) return i;
    abort();
}
static void ic_vector_take(ICVectorGroup groups[2], JSFeedbackVector *v)
{
    unsigned tag=v->slots[0].reserved_header[0];
    assert(tag==1||tag==2);
    ICVectorBucket *b=&groups[tag-1].buckets[ic_vector_bucket(v->slots[0].reserved)];
    b->vectors++;b->bytes+=v->allocation_size;b->slots+=v->slot_count;b->probes+=v->slots[0].reserved;
    for(unsigned i=0;i<v->slot_count;i++) {
        switch(v->slots[i].state) {
        case JS_IC_UNINITIALIZED:b->uninitialized++;break;
        case JS_IC_MONOMORPHIC:b->mono++;break;
        case JS_IC_POLYMORPHIC:b->poly++;break;
        case JS_IC_MEGAMORPHIC:b->mega++;break;
        case JS_IC_GENERIC:b->generic++;break;
        default:abort();
        }
    }
}
static void ic_vector_allocated(JSRuntime *rt,JSFeedbackVector *v)
{
    if(ic_vector_dumped)return;
    assert(v->slot_count&&ic_vector_phase<2);
    if(ic_vector_rt)assert(ic_vector_rt==rt);
    ic_vector_rt=rt;
    v->slots[0].reserved_header[0]=ic_vector_phase+1;
    ic_vector_groups[ic_vector_phase].allocated++;
    ic_vector_groups[ic_vector_phase].allocated_bytes+=v->allocation_size;
}
static void ic_vector_freed(JSFeedbackVector *v)
{
    if(ic_vector_dumped)return;
    unsigned tag=v->slots[0].reserved_header[0];assert(tag==1||tag==2);
    ic_vector_groups[tag-1].freed++;
    ic_vector_take(ic_vector_groups,v);
}
void qjs_ic_work_checkpoint(void)
{
    assert(ic_vector_phase==0&&!ic_vector_dumped);ic_vector_phase=1;
}
void qjs_ic_work_dump(void)
{
    ICVectorGroup groups[2];memcpy(groups,ic_vector_groups,sizeof(groups));
    uint64_t live[2]={0};struct list_head *el;
    assert(!ic_vector_dumped);
    if(ic_vector_rt)list_for_each(el,&ic_vector_rt->gc_obj_list) {
        JSGCObjectHeader *h=list_entry(el,JSGCObjectHeader,link);
        if(js_rc(h)->gc_obj_type!=JS_GC_OBJ_TYPE_FUNCTION_BYTECODE)continue;
        JSFeedbackVector *v=js_ic_feedback((JSFunctionBytecode*)h);
        if(!v||v==&js_ic_disabled_feedback)continue;
        unsigned tag=v->slots[0].reserved_header[0];assert(tag==1||tag==2);live[tag-1]++;
        ic_vector_take(groups,v);
    }
    fprintf(stderr,"VECTOR_LIFETIME {\"scope\":\"C allocation cohorts; exact IR probes after non-null/bounds guards; live at dump plus freed before dump\",\"groups\":[");
    for(unsigned g=0;g<2;g++) {
        uint64_t count=0,bytes=0;
        for(unsigned j=0;j<8;j++){count+=groups[g].buckets[j].vectors;bytes+=groups[g].buckets[j].bytes;}
        assert(groups[g].allocated==groups[g].freed+live[g]);assert(groups[g].allocated==count);assert(groups[g].allocated_bytes==bytes);
        fprintf(stderr,"%s{\"cohort\":\"%s\",\"allocated\":%llu,\"allocated_bytes\":%llu,\"freed_before_dump\":%llu,\"live_before_teardown\":%llu,\"buckets\":[",g?",":"",g?"suite":"setup",(unsigned long long)groups[g].allocated,(unsigned long long)groups[g].allocated_bytes,(unsigned long long)groups[g].freed,(unsigned long long)live[g]);
        for(unsigned j=0;j<8;j++) {
            ICVectorBucket *b=&groups[g].buckets[j];
            fprintf(stderr,"%s{\"vectors\":%llu,\"bytes\":%llu,\"slots\":%llu,\"probes\":%llu,\"uninitialized_slots\":%llu,\"mono_slots\":%llu,\"poly_slots\":%llu,\"mega_slots\":%llu,\"generic_slots\":%llu}",j?",":"",(unsigned long long)b->vectors,(unsigned long long)b->bytes,(unsigned long long)b->slots,(unsigned long long)b->probes,(unsigned long long)b->uninitialized,(unsigned long long)b->mono,(unsigned long long)b->poly,(unsigned long long)b->mega,(unsigned long long)b->generic);
        }
        fprintf(stderr,"]}");
    }
    fprintf(stderr,"]}\n");ic_vector_dumped=1;
}
