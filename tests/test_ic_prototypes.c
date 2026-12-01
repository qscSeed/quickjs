/* Exercise weak prototype handlers against real bytecode. Hash ablation proves
 * hits bypass lookup; every raw bucket is restored before further JS work. */
#define CONFIG_IC_TEST 1
#include "../quickjs.c"

static unsigned __maybe_unused checks;
#define CHECK(c) do { checks++; if (!(c)) { \
    fprintf(stderr,"prototype IC check %d: %s\n",__LINE__,#c); abort(); \
} } while (0)

#ifndef CONFIG_ASM_AARCH64
int main(void) { puts("prototype IC: native hit-path checks require AArch64"); return 0; }
#else
static JSValue eval(JSContext *ctx, const char *source)
{
    JSValue v=JS_Eval(ctx,source,strlen(source),"<ic-prototypes>",JS_EVAL_TYPE_GLOBAL);
    if(JS_IsException(v)) { JSValue e=JS_GetException(ctx); const char *s=JS_ToCString(ctx,e);fprintf(stderr,"%s\n",s?s:"exception");abort(); }
    return v;
}
static JSFunctionBytecode *bytecode(JSValue fn)
{
    CHECK(JS_IsObject(fn));CHECK(JS_VALUE_GET_OBJ(fn)->class_id==JS_CLASS_BYTECODE_FUNCTION);
    return JS_VALUE_GET_OBJ(fn)->u.func.function_bytecode;
}
static JSValue call(JSContext *ctx,JSValue fn,JSValue object)
{
    JSValue v=JS_Call(ctx,fn,JS_UNDEFINED,1,&object);
    CHECK(!JS_IsException(v));CHECK(ctx->rt->current_stack_frame==NULL);return v;
}
static int number(JSContext *ctx,JSValue value)
{
    int n=0;CHECK(!JS_IsException(value));CHECK(JS_ToInt32(ctx,&n,value)==0);JS_FreeValue(ctx,value);return n;
}
static void set(JSContext *ctx,JSValue object,const char *name,int n)
{ CHECK(JS_SetPropertyStr(ctx,object,name,JS_NewInt32(ctx,n))==1); }
static void get_is(JSContext *ctx,JSValue fn,JSValue root,int n)
{ CHECK(number(ctx,call(ctx,fn,root))==n); }
static void get_missing(JSContext *ctx,JSValue fn,JSValue root)
{ JSValue v=call(ctx,fn,root);CHECK(JS_IsUndefined(v));JS_FreeValue(ctx,v); }
static JSICHandler *handler(JSValue fn)
{
    JSFunctionBytecode *b=bytecode(fn);CHECK(b->feedback&&b->feedback->slot_count==1);
    CHECK(b->feedback->slots[0].state==JS_IC_MONOMORPHIC);
    CHECK(b->feedback->slots[0].count==1);return &b->feedback->slots[0].monomorphic;
}
static void prove_hit(JSContext *ctx,JSValue fn,JSValue root,JSObject *holder,JSAtom atom,int n)
{
    uint32_t *bucket=&holder->shape->hash_table[atom&holder->shape->prop_hash_mask],saved=*bucket;
    CHECK(saved);uint64_t misses=js_ic_test_named_misses[0];*bucket=0;
    JSValue v=JS_Call(ctx,fn,JS_UNDEFINED,1,&root);*bucket=saved;
    CHECK(!JS_IsException(v));CHECK(number(ctx,v)==n);CHECK(js_ic_test_named_misses[0]==misses);
}

static void prototype_fields(JSContext *ctx)
{
    JSValue a=JS_NewObjectProto(ctx,JS_NULL);set(ctx,a,"value",37);
    JSValue mid=JS_NewObjectProto(ctx,a),root=JS_NewObjectProto(ctx,mid);
    JSValue fn=eval(ctx,"(function(o){return o.value;})");JSAtom atom=JS_NewAtom(ctx,"value");
    get_is(ctx,fn,root,37);JSICHandler *h=handler(fn);CHECK(h->kind==JS_IC_LOAD_PROTO_FIELD);
    CHECK(h->validity&&h->validity->valid&&h->validity->dependency_count==2);
    CHECK(h->validity->holder==JS_VALUE_GET_OBJ(a));CHECK(h->validity->ref_count==1);
    prove_hit(ctx,fn,root,JS_VALUE_GET_OBJ(a),atom,37);
    set(ctx,a,"value",99);CHECK(h->validity->valid);prove_hit(ctx,fn,root,JS_VALUE_GET_OBJ(a),atom,99);
    uint64_t layout=JS_VALUE_GET_OBJ(root)->shape->ic_shape_id;
    JSICValidityCell *old=h->validity;old->ref_count++;
    set(ctx,mid,"value",55);CHECK(!old->valid);CHECK(JS_VALUE_GET_OBJ(root)->shape->ic_shape_id==layout);
    uint64_t misses=js_ic_test_named_misses[0];get_is(ctx,fn,root,55);
    CHECK(js_ic_test_named_misses[0]==misses+1);h=handler(fn);
    CHECK(h->validity!=old&&h->validity->holder==JS_VALUE_GET_OBJ(mid));
    js_ic_cell_release(ctx->rt,old);prove_hit(ctx,fn,root,JS_VALUE_GET_OBJ(mid),atom,55);
    CHECK(JS_DeleteProperty(ctx,mid,atom,JS_PROP_THROW)==1);get_is(ctx,fn,root,99);
    CHECK(handler(fn)->validity->holder==JS_VALUE_GET_OBJ(a));
    for(int i=0;i<32;i++) {char key[32];snprintf(key,sizeof(key),"padding%d",i);set(ctx,a,key,i);}
    get_is(ctx,fn,root,99);prove_hit(ctx,fn,root,JS_VALUE_GET_OBJ(a),atom,99);
    CHECK(JS_DeleteProperty(ctx,a,atom,JS_PROP_THROW)==1);get_missing(ctx,fn,root);
    CHECK(handler(fn)->kind==JS_IC_LOAD_MISSING);set(ctx,a,"value",73);get_is(ctx,fn,root,73);
    prove_hit(ctx,fn,root,JS_VALUE_GET_OBJ(a),atom,73);
    JSAtom padding=JS_NewAtom(ctx,"padding0");CHECK(JS_DeleteProperty(ctx,a,padding,JS_PROP_THROW)==1);
    get_is(ctx,fn,root,73);h=handler(fn);uint32_t previous_index=h->property_index;
    old=h->validity;old->ref_count++;CHECK(old->valid);
    CHECK(compact_properties(ctx,JS_VALUE_GET_OBJ(a))==0);CHECK(!old->valid);
    CHECK(JS_VALUE_GET_OBJ(root)->shape->ic_shape_id==layout);get_is(ctx,fn,root,73);
    CHECK(handler(fn)->property_index<previous_index);js_ic_cell_release(ctx->rt,old);
    prove_hit(ctx,fn,root,JS_VALUE_GET_OBJ(a),atom,73);JS_FreeAtom(ctx,padding);
    JSValue replacement=JS_NewObjectProto(ctx,JS_NULL);set(ctx,replacement,"value",81);
    CHECK(JS_SetPrototype(ctx,mid,replacement)==1);get_is(ctx,fn,root,81);
    CHECK(handler(fn)->validity->holder==JS_VALUE_GET_OBJ(replacement));
    JS_RunGC(ctx->rt);prove_hit(ctx,fn,root,JS_VALUE_GET_OBJ(replacement),atom,81);
    JS_FreeValue(ctx,replacement);JS_FreeAtom(ctx,atom);JS_FreeValue(ctx,fn);
    JS_FreeValue(ctx,root);JS_FreeValue(ctx,mid);JS_FreeValue(ctx,a);
}

static void reused_transition(JSContext *ctx)
{
    JSValue ancestor=JS_NewObjectProto(ctx,JS_NULL);set(ctx,ancestor,"value",13);
    JSValue mid=JS_NewObjectProto(ctx,ancestor),other=JS_NewObjectProto(ctx,ancestor);
    JSValue unaffected=JS_NewObjectProto(ctx,ancestor),root=JS_NewObjectProto(ctx,mid);
    JSShape *old_shape=JS_VALUE_GET_OBJ(mid)->shape;
    CHECK(old_shape==JS_VALUE_GET_OBJ(other)->shape&&old_shape==JS_VALUE_GET_OBJ(unaffected)->shape);
    set(ctx,other,"added",1);JSValue fn=eval(ctx,"(function(o){return o.value;})");get_is(ctx,fn,root,13);
    JSICValidityCell *old=handler(fn)->validity;CHECK(old->valid);old->ref_count++;
    set(ctx,mid,"added",2);CHECK(JS_VALUE_GET_OBJ(mid)->shape==JS_VALUE_GET_OBJ(other)->shape);
    CHECK(JS_VALUE_GET_OBJ(unaffected)->shape==old_shape);CHECK(!old->valid);CHECK(old_shape->ic_dependencies==NULL);
    get_is(ctx,fn,root,13);CHECK(handler(fn)->validity!=old);js_ic_cell_release(ctx->rt,old);
    JS_FreeValue(ctx,fn);JS_FreeValue(ctx,root);JS_FreeValue(ctx,mid);JS_FreeValue(ctx,other);
    JS_FreeValue(ctx,unaffected);JS_FreeValue(ctx,ancestor);
}

static void shared_shape_clone(JSContext *ctx)
{
    JSValue proto=JS_NewObjectProto(ctx,JS_NULL),other=JS_NewObjectProto(ctx,JS_NULL);
    set(ctx,proto,"value",23);set(ctx,other,"value",24);
    CHECK(JS_VALUE_GET_OBJ(proto)->shape==JS_VALUE_GET_OBJ(other)->shape);
    JSValue root=JS_NewObjectProto(ctx,proto),fn=eval(ctx,"(function(o){return o.value;})");
    get_is(ctx,fn,root,23);JSICValidityCell *old=handler(fn)->validity;old->ref_count++;
    uint64_t layout=JS_VALUE_GET_OBJ(root)->shape->ic_shape_id;JSAtom atom=JS_NewAtom(ctx,"value");
    CHECK(JS_DefinePropertyValue(ctx,proto,atom,JS_NewInt32(ctx,29),0)==1);
    CHECK(JS_VALUE_GET_OBJ(proto)->shape!=JS_VALUE_GET_OBJ(other)->shape);CHECK(!old->valid);
    CHECK(JS_VALUE_GET_OBJ(root)->shape->ic_shape_id==layout);get_is(ctx,fn,root,29);
    js_ic_cell_release(ctx->rt,old);prove_hit(ctx,fn,root,JS_VALUE_GET_OBJ(proto),atom,29);
    JS_FreeAtom(ctx,atom);JS_FreeValue(ctx,fn);JS_FreeValue(ctx,root);JS_FreeValue(ctx,proto);JS_FreeValue(ctx,other);
}

static void getters(JSContext *ctx)
{
    JSValue proto=JS_NewObjectProto(ctx,JS_NULL),root=JS_NewObjectProto(ctx,proto);
    set(ctx,root,"offset",40);JSAtom atom=JS_NewAtom(ctx,"value");
    JSValue getter=eval(ctx,"(function(){return this.offset+2;})");
    CHECK(JS_DefinePropertyGetSet(ctx,proto,atom,getter,JS_UNDEFINED,JS_PROP_CONFIGURABLE)==1);
    JSValue fn=eval(ctx,"(function(o){return o.value;})");get_is(ctx,fn,root,42);get_is(ctx,fn,root,42);
    JSICHandler *h=handler(fn);CHECK(h->kind==JS_IC_LOAD_GETTER&&h->validity&&h->validity->valid);
    prove_hit(ctx,fn,root,JS_VALUE_GET_OBJ(proto),atom,42);
    uint64_t layout=JS_VALUE_GET_OBJ(proto)->shape->ic_shape_id;JSICValidityCell *old=h->validity;old->ref_count++;
    getter=eval(ctx,"(function(){return this.offset+9;})");
    CHECK(JS_DefinePropertyGetSet(ctx,proto,atom,getter,JS_UNDEFINED,JS_PROP_CONFIGURABLE)==1);
    CHECK(JS_VALUE_GET_OBJ(proto)->shape->ic_shape_id==layout);CHECK(!old->valid);
    get_is(ctx,fn,root,49);get_is(ctx,fn,root,49);CHECK(handler(fn)->validity!=old);js_ic_cell_release(ctx->rt,old);
    prove_hit(ctx,fn,root,JS_VALUE_GET_OBJ(proto),atom,49);
    JS_FreeValue(ctx,fn);JS_FreeValue(ctx,root);JS_FreeValue(ctx,proto);
    /* Own getter needs the receiver-layout proof, but no weak prototype cell. */
    root=JS_NewObject(ctx);set(ctx,root,"offset",10);
    getter=eval(ctx,"(function(){return this.offset+5;})");
    CHECK(JS_DefinePropertyGetSet(ctx,root,atom,getter,JS_UNDEFINED,JS_PROP_CONFIGURABLE)==1);
    fn=eval(ctx,"(function(o){return o.value;})");get_is(ctx,fn,root,15);get_is(ctx,fn,root,15);
    CHECK(handler(fn)->kind==JS_IC_LOAD_GETTER&&!handler(fn)->validity);
    prove_hit(ctx,fn,root,JS_VALUE_GET_OBJ(root),atom,15);
    JS_FreeValue(ctx,fn);JS_FreeValue(ctx,root);JS_FreeAtom(ctx,atom);
    /* A cache hit can delete its own descriptor; retain before the callback. */
    JSValue pair=eval(ctx,"(function(){let p={get value(){if(this.erase)delete p.value;return this.expected;}};let o=Object.create(p);o.erase=false;o.expected=71;return [o,p];})()");
    root=JS_GetPropertyUint32(ctx,pair,0);fn=eval(ctx,"(function(o){return o.value;})");get_is(ctx,fn,root,71);
    set(ctx,root,"erase",1);get_is(ctx,fn,root,71);get_missing(ctx,fn,root);JS_RunGC(ctx->rt);
    JS_FreeValue(ctx,fn);JS_FreeValue(ctx,root);JS_FreeValue(ctx,pair);
}

static void receiver_preserving(JSContext *ctx)
{
    JSValue proto=JS_NewObjectProto(ctx,JS_NULL),root=JS_NewObjectProto(ctx,proto);
    JSAtom atom=JS_NewAtom(ctx,"value");set(ctx,root,"offset",66);
    JSValue method=eval(ctx,"(function(){return this.offset;})");
    CHECK(JS_SetProperty(ctx,proto,atom,method)==1);
    JSValue fn=eval(ctx,"(function(o){return o.value();})");get_is(ctx,fn,root,66);get_is(ctx,fn,root,66);
    CHECK(handler(fn)->kind==JS_IC_LOAD_PROTO_FIELD);
    prove_hit(ctx,fn,root,JS_VALUE_GET_OBJ(proto),atom,66);
    JSValue getter=eval(ctx,"(function(){return function(){return this.offset+1;};})");
    CHECK(JS_DefinePropertyGetSet(ctx,proto,atom,getter,JS_UNDEFINED,JS_PROP_CONFIGURABLE)==1);
    get_is(ctx,fn,root,67);get_is(ctx,fn,root,67);CHECK(handler(fn)->kind==JS_IC_LOAD_GETTER);
    prove_hit(ctx,fn,root,JS_VALUE_GET_OBJ(proto),atom,67);
    JS_FreeValue(ctx,fn);JS_FreeValue(ctx,root);JS_FreeValue(ctx,proto);JS_FreeAtom(ctx,atom);
}

static void missing(JSContext *ctx)
{
    JSValue proto=JS_NewObjectProto(ctx,JS_NULL);set(ctx,proto,"padding",17);
    JSValue root=JS_NewObjectProto(ctx,proto),fn=eval(ctx,"(function(o){return o.absent;})");
    JSAtom atom=JS_NewAtom(ctx,"absent"),padding=JS_NewAtom(ctx,"padding");get_missing(ctx,fn,root);
    JSICHandler *h=handler(fn);CHECK(h->kind==JS_IC_LOAD_MISSING&&h->validity&&h->validity->valid);
    /* Make generic lookup see a scalar without changing the cache guards.
     * Restore the temporary descriptor before any owner cleanup or JS work. */
    JSObject *holder=JS_VALUE_GET_OBJ(proto);JSProperty *value;JSShapeProperty *pr=find_own_property(&value,holder,padding);
    CHECK(pr);uint32_t *bucket=&holder->shape->hash_table[atom&holder->shape->prop_hash_mask],saved=*bucket;
    uint32_t next=pr->hash_next;JSAtom key=pr->atom;pr->atom=atom;pr->hash_next=0;
    *bucket=(pr-get_shape_prop(holder->shape))+1;uint64_t misses=js_ic_test_named_misses[0];
    JSValue v=JS_Call(ctx,fn,JS_UNDEFINED,1,&root);
    *bucket=saved;pr->hash_next=next;pr->atom=key;
    CHECK(JS_IsUndefined(v));JS_FreeValue(ctx,v);CHECK(js_ic_test_named_misses[0]==misses);
    set(ctx,proto,"absent",29);get_is(ctx,fn,root,29);CHECK(handler(fn)->kind==JS_IC_LOAD_PROTO_FIELD);
    JS_FreeAtom(ctx,atom);JS_FreeAtom(ctx,padding);JS_FreeValue(ctx,fn);JS_FreeValue(ctx,root);JS_FreeValue(ctx,proto);
}

static void typed_length(JSContext *ctx)
{
    JSValue root=eval(ctx,"new Uint8Array(8)"),fn=eval(ctx,"(function(o){return o.length;})");
    JSAtom atom=JS_ATOM_length;get_is(ctx,fn,root,8);JSICHandler *h=handler(fn);
    CHECK(h->kind==JS_IC_TYPED_ARRAY_LENGTH&&h->validity&&h->validity->valid);
    JSObject *holder=h->validity->holder;prove_hit(ctx,fn,root,holder,atom,8);
    JSProperty *property;CHECK(find_own_property(&property,holder,atom));
    JSValue saved=JS_DupValue(ctx,JS_MKPTR(JS_TAG_OBJECT,property->u.getset.getter));
    JSICValidityCell *old=h->validity;old->ref_count++;uint64_t layout=holder->shape->ic_shape_id;
    JSValue getter=eval(ctx,"(function(){return 101;})");
    CHECK(JS_DefinePropertyGetSet(ctx,JS_MKPTR(JS_TAG_OBJECT,holder),atom,getter,JS_UNDEFINED,JS_PROP_CONFIGURABLE)==1);
    CHECK(holder->shape->ic_shape_id==layout);CHECK(!old->valid);get_is(ctx,fn,root,101);
    CHECK(handler(fn)->kind==JS_IC_LOAD_GETTER);js_ic_cell_release(ctx->rt,old);
    CHECK(JS_DefinePropertyGetSet(ctx,JS_MKPTR(JS_TAG_OBJECT,holder),atom,saved,JS_UNDEFINED,JS_PROP_CONFIGURABLE)==1);
    get_is(ctx,fn,root,8);CHECK(handler(fn)->kind==JS_IC_TYPED_ARRAY_LENGTH);prove_hit(ctx,fn,root,holder,atom,8);
    JSValue buffer=JS_GetPropertyStr(ctx,root,"buffer");JS_DetachArrayBuffer(ctx,buffer);
    get_is(ctx,fn,root,0);CHECK(handler(fn)->validity->valid);JS_FreeValue(ctx,buffer);
    JS_FreeValue(ctx,fn);JS_FreeValue(ctx,root);
    root=eval(ctx,"new Uint8Array(new ArrayBuffer(8,{maxByteLength:16}))");fn=eval(ctx,"(function(o){return o.length;})");
    get_is(ctx,fn,root,8);JSValue resize=eval(ctx,"(function(o,n){o.buffer.resize(n);})");
    for(int n=4;n<=12;n+=8) {JSValue args[]={root,JS_NewInt32(ctx,n)};JSValue v=JS_Call(ctx,resize,JS_UNDEFINED,2,args);CHECK(!JS_IsException(v));JS_FreeValue(ctx,v);get_is(ctx,fn,root,n);}
    CHECK(handler(fn)->kind==JS_IC_TYPED_ARRAY_LENGTH);JS_FreeValue(ctx,resize);
    CHECK(JS_DefinePropertyValueStr(ctx,root,"length",JS_NewInt32(ctx,33),JS_PROP_CONFIGURABLE)==1);
    get_is(ctx,fn,root,33);CHECK(JS_DeleteProperty(ctx,root,atom,JS_PROP_THROW)==1);get_is(ctx,fn,root,12);
    JS_FreeValue(ctx,fn);JS_FreeValue(ctx,root);
}

static void lifecycle(JSContext *ctx)
{
    JSValue proto=JS_NewObjectProto(ctx,JS_NULL);set(ctx,proto,"value",22);
    CHECK(js_shape_prepare_update(ctx,JS_VALUE_GET_OBJ(proto),NULL)==0);
    JSValue root=JS_NewObjectProto(ctx,proto),fn=eval(ctx,"(function(o){return o.value;})");
    JSValue other=eval(ctx,"(function(o){return o.value;})");get_is(ctx,fn,root,22);get_is(ctx,other,root,22);
    JSICValidityCell *cell=handler(fn)->validity;cell->ref_count++;
    JSICValidityCell *survivor=handler(other)->validity;CHECK(survivor!=cell);
    JS_FreeValue(ctx,fn);CHECK(cell->ref_count==1&&cell->valid);js_ic_cell_release(ctx->rt,cell);
    CHECK(survivor->valid&&JS_VALUE_GET_OBJ(proto)->shape->ic_dependencies);
    survivor->ref_count++;JS_FreeValue(ctx,other);JS_FreeValue(ctx,root);JS_FreeValue(ctx,proto);JS_RunGC(ctx->rt);
    CHECK(!survivor->valid);for(uint32_t i=0;i<survivor->dependency_count;i++)CHECK(!survivor->dependencies[i].shape);
    js_ic_cell_release(ctx->rt,survivor);
}

static void metadata_lifetime(JSContext *ctx)
{
    JSRuntime *rt=ctx->rt;
    JSValue proto=JS_NewObjectProto(ctx,JS_NULL);set(ctx,proto,"value",22);
    JSValue root=JS_NewObjectProto(ctx,proto),fn=eval(ctx,"(function(o){return o.value;})");
    JSFeedbackVector *feedback=js_ic_feedback_prepare(rt,bytecode(fn));CHECK(feedback&&feedback->slot_count==1);
    JSMemoryUsage before,after;JS_ComputeMemoryUsage(rt,&before);get_is(ctx,fn,root,22);JS_ComputeMemoryUsage(rt,&after);
    JSICFeedbackSlot *slot=&feedback->slots[0];JSICValidityCell *cell=slot->monomorphic.validity;
    int64_t bytes=sizeof(*cell)+cell->dependency_count*sizeof(JSICDependency);
    CHECK(after.js_func_size-before.js_func_size==bytes);CHECK(after.memory_used_count-before.memory_used_count==1);
    js_ic_feedback_record(rt,slot,&slot->monomorphic);CHECK(cell->ref_count==1&&cell->valid);
    JSICHandler copy=slot->monomorphic;
    for(uint64_t i=1;i<JS_IC_MAX_POLYMORPHIC;i++) {
        copy.shape_id=UINT64_MAX-i;js_ic_feedback_record(rt,slot,&copy);
        CHECK(slot->state==JS_IC_POLYMORPHIC&&slot->count==i+1);CHECK(cell->ref_count==i+1);
    }
    js_ic_feedback_record(rt,slot,&slot->polymorphic[0]);CHECK(cell->ref_count==JS_IC_MAX_POLYMORPHIC);
    CHECK(slot->monomorphic.validity==cell); /* primary mirror is borrowed */
    JS_ComputeMemoryUsage(rt,&after);
    CHECK(after.js_func_size-before.js_func_size==bytes+JS_IC_MAX_POLYMORPHIC*sizeof(JSICHandler));
    CHECK(after.memory_used_count-before.memory_used_count==2);
    copy.shape_id=UINT64_MAX-100;js_ic_feedback_record(rt,slot,&copy);
    CHECK(slot->state==JS_IC_MEGAMORPHIC&&slot->polymorphic==NULL);
    CHECK(JS_VALUE_GET_OBJ(proto)->shape->ic_dependencies==NULL);
    JS_ComputeMemoryUsage(rt,&after);CHECK(after.js_func_size==before.js_func_size);
    JS_FreeValue(ctx,fn);JS_FreeValue(ctx,root);JS_FreeValue(ctx,proto);
}

static void optional_cell_oom(JSContext *ctx)
{
    JSRuntime *rt=ctx->rt;
    JSValue proto=JS_NewObjectProto(ctx,JS_NULL);set(ctx,proto,"value",22);
    JSValue root=JS_NewObjectProto(ctx,proto),fn=eval(ctx,"(function(o){return o.value;})");
    JSFeedbackVector *feedback=js_ic_feedback_prepare(rt,bytecode(fn));CHECK(feedback&&feedback->slot_count==1);
    size_t limit=rt->malloc_ctx.malloc_state.malloc_limit,size=sizeof(JSICValidityCell)+sizeof(JSICDependency);
    void *held[4096];size_t count=0;JSAtom atom=JS_NewAtom(ctx,"value");
    JS_ThrowTypeError(ctx,"prototype IC OOM keeps pending exception");JS_SetMemoryLimit(rt,0);
    while(count<countof(held)) {void *p=js_malloc_rt(rt,size);if(!p)break;held[count++]=p;}
    CHECK(count<countof(held));js_ic_named_record(rt,bytecode(fn),feedback->slots[0].pc_offset,root,atom,FALSE);
    JS_SetMemoryLimit(rt,limit);while(count)js_free_rt(rt,held[--count]);
    CHECK(handler(fn)->kind==JS_IC_FALLBACK&&!handler(fn)->validity);
    CHECK(JS_VALUE_GET_OBJ(proto)->shape->ic_dependencies==NULL);
    JSValue e=JS_GetException(ctx);const char *text=JS_ToCString(ctx,e);
    CHECK(text&&strstr(text,"prototype IC OOM keeps pending exception"));JS_FreeCString(ctx,text);JS_FreeValue(ctx,e);
    uint64_t misses=js_ic_test_named_misses[0];get_is(ctx,fn,root,22);get_is(ctx,fn,root,22);
    CHECK(js_ic_test_named_misses[0]==misses);
    JS_FreeAtom(ctx,atom);JS_FreeValue(ctx,fn);JS_FreeValue(ctx,root);JS_FreeValue(ctx,proto);
}

int main(void)
{
    JSRuntime *rt=JS_NewRuntime();CHECK(rt);JS_SetMaxStackSize(rt,8*1024*1024);
    JSContext *ctx=JS_NewContext(rt);CHECK(ctx);
    prototype_fields(ctx);reused_transition(ctx);shared_shape_clone(ctx);getters(ctx);receiver_preserving(ctx);missing(ctx);typed_length(ctx);lifecycle(ctx);metadata_lifetime(ctx);optional_cell_oom(ctx);
    JS_FreeContext(ctx);JS_FreeRuntime(rt);printf("prototype IC: %u checks passed; guarded fields/getters/missing/intrinsic bypass lookup\n",checks);
    return 0;
}
#endif
