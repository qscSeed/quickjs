/* Exact C lifecycle events. No native-handler, guard, owner or GC policy change. */
_Static_assert(sizeof(JSICValidityCell)==24,"diagnostic uses existing padding");
_Static_assert(offsetof(JSICValidityCell,dependencies)==24,"dependency layout unchanged");
_Static_assert(offsetof(JSICValidityCell,diagnostic_tag)==20,"diagnostic tag is padding");
_Static_assert(offsetof(JSICValidityCell,valid)==JS_ASM_IC_CELL_VALID,"IR validity layout unchanged");
_Static_assert(offsetof(JSICValidityCell,holder)==JS_ASM_IC_CELL_HOLDER,"IR holder layout unchanged");
typedef struct {
    uint64_t allocated, bytes, dependencies, freed, freed_bytes;
    uint64_t releases, invalidated, detached_nodes, live, live_bytes, peak, peak_bytes;
    uint64_t depths[8];
    uint64_t releases_by_reason[IC_DIAG_REASON_COUNT], frees_by_reason[IC_DIAG_REASON_COUNT];
} ICDiagGroup;
typedef struct {
    const char *file;
    unsigned line;
    uint64_t calls[2], nonempty[2];
} ICDiagSite;
static ICDiagGroup ic_diag_groups[4];
static ICDiagSite ic_diag_sites[32];
static uint64_t ic_diag_phase_releases[2],ic_diag_phase_frees[2],ic_diag_phase_invalidated[2],ic_diag_phase_detached[2];
static JSRuntime *ic_diag_rt;
static unsigned ic_diag_phase,ic_diag_dumped,ic_diag_site_count;
static uint64_t ic_diag_mega_clears[2][IC_DIAG_REASON_COUNT][8];
static size_t ic_diag_cell_bytes(JSICValidityCell *cell)
{ return sizeof(*cell)+(size_t)cell->dependency_count*sizeof(JSICDependency); }
static unsigned ic_diag_group(JSICValidityCell *cell)
{ assert(cell->diagnostic_tag>=1&&cell->diagnostic_tag<=4);return cell->diagnostic_tag-1; }
static void ic_diag_cell_allocated(JSRuntime *rt,JSICValidityCell *cell,unsigned purpose)
{
    if(ic_diag_dumped)return;
    assert(purpose<2&&ic_diag_phase<2);if(ic_diag_rt)assert(ic_diag_rt==rt);ic_diag_rt=rt;
    unsigned tag=ic_diag_phase*2+purpose;cell->diagnostic_tag=tag+1;
    ICDiagGroup *g=&ic_diag_groups[tag];size_t bytes=ic_diag_cell_bytes(cell);
    g->allocated++;g->bytes+=bytes;g->dependencies+=cell->dependency_count;
    g->live++;g->live_bytes+=bytes;
    if(g->peak<g->live)g->peak=g->live;
    if(g->peak_bytes<g->live_bytes)g->peak_bytes=g->live_bytes;
    unsigned bucket=cell->dependency_count<7?cell->dependency_count:7;g->depths[bucket]++;
}
static void ic_diag_cell_released(JSICValidityCell *cell,unsigned reason)
{
    if(ic_diag_dumped)return;
    assert(reason<IC_DIAG_REASON_COUNT);ICDiagGroup *g=&ic_diag_groups[ic_diag_group(cell)];
    g->releases++;g->releases_by_reason[reason]++;ic_diag_phase_releases[ic_diag_phase]++;
}
static void ic_diag_cell_freed(JSICValidityCell *cell,unsigned reason)
{
    if(ic_diag_dumped)return;
    ICDiagGroup *g=&ic_diag_groups[ic_diag_group(cell)];size_t bytes=ic_diag_cell_bytes(cell);
    assert(reason<IC_DIAG_REASON_COUNT);g->freed++;g->frees_by_reason[reason]++;g->freed_bytes+=bytes;assert(g->live&&g->live_bytes>=bytes);
    g->live--;g->live_bytes-=bytes;ic_diag_phase_frees[ic_diag_phase]++;
}
static void ic_diag_mega_cleared(JSICHandler *entry,unsigned reason)
{
    if(ic_diag_dumped||!entry->shape_id)return;
    assert(reason<IC_DIAG_REASON_COUNT&&entry->kind<8);
    ic_diag_mega_clears[ic_diag_phase][reason][entry->kind]++;
}
static void ic_diag_cell_invalidated(JSICValidityCell *cell)
{
    if(ic_diag_dumped)return;
    ICDiagGroup *g=&ic_diag_groups[ic_diag_group(cell)];g->detached_nodes++;
    ic_diag_phase_detached[ic_diag_phase]++;
    if(cell->valid){g->invalidated++;ic_diag_phase_invalidated[ic_diag_phase]++;}
}
static void ic_diag_shape_invalidation(JSShape *shape,const char *file,unsigned line)
{
    if(ic_diag_dumped)return;
    unsigned i;
    for(i=0;i<ic_diag_site_count;i++)if(ic_diag_sites[i].line==line&&!strcmp(ic_diag_sites[i].file,file))break;
    if(i==ic_diag_site_count){assert(i<countof(ic_diag_sites));ic_diag_sites[i].file=file;ic_diag_sites[i].line=line;ic_diag_site_count++;}
    ic_diag_sites[i].calls[ic_diag_phase]++;
    ic_diag_sites[i].nonempty[ic_diag_phase]+=shape->ic_dependencies!=NULL;
}
typedef struct { JSICValidityCell *cell;uint64_t owners; } ICDiagLive;
static void ic_diag_add_live(ICDiagLive *set,size_t capacity,JSICValidityCell *cell)
{
    if(!cell)return;
    size_t index=((uintptr_t)cell>>4)&(capacity-1),tries=0;
    while(set[index].cell&&set[index].cell!=cell){index=(index+1)&(capacity-1);assert(++tries<capacity);}
    set[index].cell=cell;set[index].owners++;
}
void qjs_ic_work_checkpoint(void)
{ assert(!ic_diag_phase&&!ic_diag_dumped);ic_diag_phase=1; }
void qjs_ic_work_dump(void)
{
    assert(!ic_diag_dumped);size_t expected=0,capacity=16;
    for(unsigned i=0;i<4;i++)expected+=ic_diag_groups[i].live;
    while(capacity<expected*4+16){assert(capacity<=SIZE_MAX/2);capacity*=2;}
    /* Dump-only host memory, outside the measured workload and JS allocator
     * state. Use the existing system allocator pair with a private account. */
    JSMallocState host_state={.malloc_limit=SIZE_MAX};
    ICDiagLive *set=js_def_malloc(&host_state,capacity*sizeof(*set));assert(set);
    memset(set,0,capacity*sizeof(*set));
    if(ic_diag_rt){
        struct list_head *el;
        list_for_each(el,&ic_diag_rt->gc_obj_list){
            JSGCObjectHeader *h=list_entry(el,JSGCObjectHeader,link);
            if(js_rc(h)->gc_obj_type!=JS_GC_OBJ_TYPE_FUNCTION_BYTECODE)continue;
            JSFeedbackVector *v=js_ic_feedback((JSFunctionBytecode *)h);
            if(!v||v==&js_ic_disabled_feedback)continue;
            for(unsigned i=0;i<v->slot_count;i++){
                JSICFeedbackSlot *slot=&v->slots[i];
                if(slot->state==JS_IC_MONOMORPHIC)ic_diag_add_live(set,capacity,slot->monomorphic.validity);
                else if(slot->state==JS_IC_POLYMORPHIC)for(unsigned j=0;j<slot->count;j++)ic_diag_add_live(set,capacity,slot->polymorphic[j].validity);
            }
        }
        JSICMegamorphicCache *mega=ic_diag_rt->ic_mega;
        if(mega)for(unsigned store=0;store<2;store++)for(unsigned table=0;table<2;table++){
            JSICHandler *entries=table?mega->secondary[store]:mega->primary[store];
            unsigned count=1u<<(table?JS_IC_MEGA_SECONDARY_BITS:JS_IC_MEGA_PRIMARY_BITS);
            for(unsigned i=0;i<count;i++)if(entries[i].shape_id)ic_diag_add_live(set,capacity,entries[i].validity);
        }
    }
    uint64_t live[4]={0},bytes[4]={0},valid[4]={0},attached[4]={0};
    for(size_t i=0;i<capacity;i++)if(set[i].cell){
        JSICValidityCell *cell=set[i].cell;unsigned g=ic_diag_group(cell);
        assert(cell->ref_count==set[i].owners);live[g]++;bytes[g]+=ic_diag_cell_bytes(cell);valid[g]+=cell->valid!=0;
        for(unsigned j=0;j<cell->dependency_count;j++)attached[g]+=cell->dependencies[j].shape!=NULL;
    }
    js_def_free(&host_state,set);assert(host_state.malloc_count==0&&host_state.malloc_size==0);
    fprintf(stderr,"CELL_LIFETIME {\"scope\":\"UNSCORED C lifecycle counts; allocation cohorts; unique live-handler enumeration before teardown\",\"groups\":[");
    for(unsigned i=0;i<4;i++){
        ICDiagGroup *g=&ic_diag_groups[i];assert(g->allocated==g->freed+live[i]);assert(g->bytes==g->freed_bytes+bytes[i]);
        assert(g->live==live[i]&&g->live_bytes==bytes[i]);
        fprintf(stderr,"%s{\"cohort\":\"%s\",\"purpose\":\"%s\",\"allocated\":%llu,\"bytes\":%llu,\"dependencies\":%llu,\"freed\":%llu,\"freed_bytes\":%llu,\"live\":%llu,\"live_bytes\":%llu,\"valid_live\":%llu,\"attached_live_dependencies\":%llu,\"peak_live\":%llu,\"peak_bytes\":%llu,\"releases\":%llu,\"invalidated\":%llu,\"detached_nodes\":%llu,\"depths\":[",
            i?",":"",i/2?"suite":"setup",i%2?"store":"load",
            (unsigned long long)g->allocated,(unsigned long long)g->bytes,(unsigned long long)g->dependencies,
            (unsigned long long)g->freed,(unsigned long long)g->freed_bytes,(unsigned long long)live[i],(unsigned long long)bytes[i],
            (unsigned long long)valid[i],(unsigned long long)attached[i],(unsigned long long)g->peak,(unsigned long long)g->peak_bytes,
            (unsigned long long)g->releases,(unsigned long long)g->invalidated,(unsigned long long)g->detached_nodes);
        for(unsigned j=0;j<8;j++)fprintf(stderr,"%s%llu",j?",":"",(unsigned long long)g->depths[j]);
        fprintf(stderr,"],\"releases_by_reason\":[");
        uint64_t releases=0,frees=0;
        for(unsigned j=0;j<IC_DIAG_REASON_COUNT;j++){fprintf(stderr,"%s%llu",j?",":"",(unsigned long long)g->releases_by_reason[j]);releases+=g->releases_by_reason[j];}
        fprintf(stderr,"],\"frees_by_reason\":[");
        for(unsigned j=0;j<IC_DIAG_REASON_COUNT;j++){fprintf(stderr,"%s%llu",j?",":"",(unsigned long long)g->frees_by_reason[j]);frees+=g->frees_by_reason[j];}
        assert(releases==g->releases&&frees==g->freed&&g->invalidated<=g->allocated&&g->detached_nodes<=g->dependencies);
        fprintf(stderr,"]}");
    }
    fprintf(stderr,"],\"events\":[");
    for(unsigned i=0;i<2;i++)fprintf(stderr,"%s{\"phase\":\"%s\",\"releases\":%llu,\"frees\":%llu,\"invalidated\":%llu,\"detached_nodes\":%llu}",i?",":"",i?"suite":"setup",(unsigned long long)ic_diag_phase_releases[i],(unsigned long long)ic_diag_phase_frees[i],(unsigned long long)ic_diag_phase_invalidated[i],(unsigned long long)ic_diag_phase_detached[i]);
    fprintf(stderr,"],\"invalidation_sites\":[");
    for(unsigned i=0;i<ic_diag_site_count;i++){
        ICDiagSite *s=&ic_diag_sites[i];
        fprintf(stderr,"%s{\"file\":\"%s\",\"line\":%u,\"setup_calls\":%llu,\"setup_nonempty\":%llu,\"suite_calls\":%llu,\"suite_nonempty\":%llu}",i?",":"",s->file,s->line,(unsigned long long)s->calls[0],(unsigned long long)s->nonempty[0],(unsigned long long)s->calls[1],(unsigned long long)s->nonempty[1]);
    }
    fprintf(stderr,"],\"reason_order\":[\"record_local\",\"observation\",\"allocation_borrow\",\"feedback_clear\",\"replace\",\"evict\",\"runtime_clear\"],\"megamorphic_clears\":[");
    for(unsigned phase=0;phase<2;phase++){
        fprintf(stderr,"%s[",phase?",":"");
        for(unsigned reason=0;reason<IC_DIAG_REASON_COUNT;reason++){
            fprintf(stderr,"%s[",reason?",":"");
            for(unsigned kind=0;kind<8;kind++)fprintf(stderr,"%s%llu",kind?",":"",(unsigned long long)ic_diag_mega_clears[phase][reason][kind]);
            fprintf(stderr,"]");
        }
        fprintf(stderr,"]");
    }
    fprintf(stderr,"]}\n");ic_diag_dumped=1;
}
