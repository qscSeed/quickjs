/* Store-transition hits must survive destruction of every preceding instance
 * and intermediate shape, without retaining receivers or skipping semantics. */
#define CONFIG_IC_TEST 1
#include "../quickjs.c"
#include "ic-site-test.h"

static unsigned checks;
#define CHECK(c) do { checks++; if (!(c)) { fprintf(stderr,"transition IC %d: %s\n",__LINE__,#c); abort(); } } while (0)
static JSValue eval(JSContext *ctx, const char *source)
{
    JSValue value = JS_Eval(ctx, source, strlen(source), "<transition-ic>", JS_EVAL_TYPE_GLOBAL);
    if (JS_IsException(value)) {
        JSValue error=JS_GetException(ctx);const char *text=JS_ToCString(ctx,error);
        fprintf(stderr,"%s\n",text?text:"exception");abort();
    }
    return value;
}
static JSValue call(JSContext *ctx, JSValue fn, int argc, JSValue *args)
{
    JSValue result=JS_Call(ctx,fn,JS_UNDEFINED,argc,args);
    CHECK(!JS_IsException(result));return result;
}
static JSFunctionBytecode *bytecode(JSValue fn)
{ return JS_VALUE_GET_OBJ(fn)->u.func.function_bytecode; }
static JSClassID token_class;
static unsigned finalized;
static void token_finalizer(JSRuntime *rt, JSValue value)
{ (void)rt;(void)value;finalized++; }

static void owners_and_weak_proto(JSContext *ctx)
{
    JS_NewClassID(&token_class);
    JSClassDef definition={"TransitionToken",.finalizer=token_finalizer};
    CHECK(JS_NewClass(ctx->rt,token_class,&definition)==0);
    JSValue fn=eval(ctx,"(function(o,v){o.x=v;})"),proto=JS_NewObjectClass(ctx,token_class);
    JSValue first=JS_NewObjectProto(ctx,proto),args[]={first,JS_NewInt32(ctx,0)};
    JSValue result=call(ctx,fn,2,args);JS_FreeValue(ctx,result);JS_FreeValue(ctx,first);
    unsigned before=finalized;
    uint64_t hits=js_ic_test_transition_hits;
    for(unsigned i=0;i<24;i++) {
        JSValue object=JS_NewObjectProto(ctx,proto),value=JS_NewObjectClass(ctx,token_class);
        CHECK(js_rc(JS_VALUE_GET_OBJ(value))->ref_count==1);
        args[0]=object;args[1]=value;result=call(ctx,fn,2,args);JS_FreeValue(ctx,result);
        CHECK(js_rc(JS_VALUE_GET_OBJ(value))->ref_count==2);
        JS_FreeValue(ctx,value);CHECK(finalized==before+i);
        JS_FreeValue(ctx,object);CHECK(finalized==before+i+1);
    }
#ifdef CONFIG_ASM_AARCH64
    CHECK(js_ic_test_transition_hits==hits+24);
    JSICValidityCell *cell=js_ic_feedback(bytecode(fn))->slots[0].monomorphic.validity;CHECK(cell&&cell->valid);
#else
    CHECK(js_ic_test_transition_hits==hits);
#endif
    JS_FreeValue(ctx,proto);JS_RunGC(ctx->rt);
    CHECK(finalized==before+25); /* feedback cannot retain the prototype */
#ifdef CONFIG_ASM_AARCH64
    CHECK(!cell->valid);
#endif
    JS_FreeValue(ctx,fn);
}

static void transient(JSContext *ctx, BOOL keyed)
{
    JSValue fn=eval(ctx,keyed ?
        "(function(n,a,b,c){let o={};o[a]=n;o[b]=n+1;o[c]=n+2;return o;})" :
        "(function(n){let o={};o.first=n;o.second=n+1;o.third=n+2;return o;})");
    JSAtom atoms[]={JS_NewAtom(ctx,"first"),JS_NewAtom(ctx,"second"),JS_NewAtom(ctx,"third")};
    JSValue args[]={JS_NewInt32(ctx,1),JS_AtomToValue(ctx,atoms[0]),JS_AtomToValue(ctx,atoms[1]),JS_AtomToValue(ctx,atoms[2])};
    JSValue object=call(ctx,fn,keyed?4:1,args);JS_FreeValue(ctx,object);JS_RunGC(ctx->rt);
    uint64_t hits=js_ic_test_transition_hits;
    uint64_t misses=keyed?js_ic_test_keyed_misses[1]:js_ic_test_named_misses[1];
#ifdef CONFIG_ASM_AARCH64
    CHECK(js_ic_feedback(bytecode(fn))&&js_ic_feedback(bytecode(fn))->slot_count==3);
    for(unsigned i=0;i<3;i++)CHECK(js_ic_feedback(bytecode(fn))->slots[i].monomorphic.kind==JS_IC_STORE_TRANSITION);
#endif
    uint64_t identity=0;
    for(int i=0;i<96;i++) {
        args[0]=JS_NewInt32(ctx,i);object=call(ctx,fn,keyed?4:1,args);
        JSShape *shape=JS_VALUE_GET_OBJ(object)->shape;
        for(unsigned j=0;j<3;j++) {
            JSValue value=JS_GetProperty(ctx,object,atoms[j]);int number;
            CHECK(!JS_IsException(value)&&JS_ToInt32(ctx,&number,value)==0&&number==i+(int)j);JS_FreeValue(ctx,value);
        }
        if(!identity)identity=shape->ic_shape_id;
#ifdef CONFIG_ASM_AARCH64
        CHECK(identity==shape->ic_shape_id);
#endif
        JS_FreeValue(ctx,object);JS_RunGC(ctx->rt);
    }
#ifdef CONFIG_ASM_AARCH64
    CHECK(js_ic_test_transition_hits-hits==96*3);
    CHECK((keyed?js_ic_test_keyed_misses[1]:js_ic_test_named_misses[1])==misses);
#else
    CHECK(js_ic_test_transition_hits==hits);
    CHECK((keyed?js_ic_test_keyed_misses[1]:js_ic_test_named_misses[1])==misses);
#endif
    for(unsigned j=0;j<3;j++){JS_FreeValue(ctx,args[j+1]);JS_FreeAtom(ctx,atoms[j]);}
    JS_FreeValue(ctx,fn);
}

static void semantics(JSContext *ctx)
{
    JSValue value=eval(ctx,
        "(function(){"
        "function ok(x){if(!x)throw Error('transition semantics');}"
        "function named(o,v){'use strict';o.x=v;return o;}"
        "function keyed(o,k,v){'use strict';o[k]=v;return o;}"
        "function throws(f){let yes=false;try{f();}catch(e){yes=e instanceof TypeError;}ok(yes);}"
        "let p={},make=()=>Object.create(p);"
        "for(let i=0;i<24;i++){ok(named(make(),i).x===i);ok(keyed(make(),'x',i).x===i);}"
        "let count=0;Object.defineProperty(p,'x',{set(v){count++;this.seen=v;},configurable:true});"
        "let a=make();named(a,10);ok(!Object.hasOwn(a,'x')&&a.seen===10);"
        "let b=make();keyed(b,'x',11);ok(!Object.hasOwn(b,'x')&&b.seen===11&&count===2);"
        "Object.defineProperty(p,'x',{value:12,writable:false,configurable:true});"
        "throws(()=>named(make(),13));throws(()=>keyed(make(),'x',14));"
        "Object.defineProperty(p,'x',{value:15,writable:true,configurable:true});"
        "for(let i=0;i<12;i++)ok(named(make(),i).x===i);"
        "delete p.x;let q={};Object.setPrototypeOf(p,q);"
        "Object.defineProperty(q,'x',{set(v){this.seen=v+1;},configurable:true});"
        "a=make();named(a,18);ok(a.seen===19&&!Object.hasOwn(a,'x'));delete q.x;"
        "for(let i=0;i<12;i++)ok(named(make(),i).x===i);"
        "for(let f of [Object.preventExtensions,Object.seal,Object.freeze]){"
        "let o=f(make());throws(()=>named(o,1));throws(()=>keyed(o,'x',1));ok(!Object.hasOwn(o,'x'));}"
        "let conversion=0,k={toString(){conversion++;return 'x';}};a=make();keyed(a,k,20);ok(a.x===20&&conversion===1);"
        "k={toString(){conversion++;throw Error('key');}};try{keyed(a,k,21);}catch(e){ok(e.message==='key');}ok(conversion===2&&a.x===20);"
        "let s=Symbol('x');for(let i=0;i<24;i++){let o=make();keyed(o,s,i);ok(o[s]===i);}"
        "for(let i=0;i<24;i++){let o=make();keyed(o,123,i);ok(o[123]===i);}"
        "let target={},proxy=new Proxy(target,{set(o,k,v,r){count++;return Reflect.set(o,k,v,r);}});"
        "let before=count;named(proxy,33);ok(count===before+1&&target.x===33);"
        "let pp=new Proxy({}, {getOwnPropertyDescriptor(){throw Error('descriptor');},set(o,k,v,r){Object.defineProperty(r,'seen',{value:v,configurable:true});return true;}});"
        "a=Object.create(pp);named(a,34);ok(a.seen===34&&!Object.hasOwn(a,'x'));"
        "let own={x:0};for(let i=0;i<30;i++)named(own,i);ok(own.x===29);"
        "Object.defineProperty(own,'x',{writable:false});throws(()=>named(own,40));"
        "let array=[];for(let i=0;i<30;i++)keyed(array,i,i);ok(array.length===30&&array[29]===29);"
        "let typed=new Uint8Array(4);keyed(typed,0,257);ok(typed[0]===1);"
        "return true;})()");
    CHECK(JS_ToBool(ctx,value)==1);JS_FreeValue(ctx,value);
}

/* Exercise the allocation API directly as well, including shared destination
 * adoption, poisoned guards, ID exhaustion and both success/error ownership. */
static void allocator(JSContext *ctx)
{
    JSRuntime *rt=ctx->rt;
    JSValue proto=JS_NewObjectProto(ctx,JS_NULL),fn=eval(ctx,"(function(o,v){o.x=v;})");
    JSAtom atom=JS_NewAtom(ctx,"x");
    JSFeedbackVector *feedback=js_ic_feedback_prepare(rt,bytecode(fn));CHECK(feedback&&feedback->slot_count==1);
    JSValue first=JS_NewObjectProto(ctx,proto);
    JSICStoreObservation observation=js_ic_store_begin(ctx,ic_site_pc(bytecode(fn),0),first,atom,FALSE);
    CHECK(observation.source&&observation.validity);
    CHECK(JS_SetProperty(ctx,first,atom,JS_NewInt32(ctx,1))==1);
    js_ic_store_end(ctx,bytecode(fn),&observation,first,atom,1);
    JSICHandler *handler=&feedback->slots[0].monomorphic;CHECK(handler->kind==JS_IC_STORE_TRANSITION);
    uint64_t id=JS_VALUE_GET_OBJ(first)->shape->ic_shape_id;
    /* A different site's logical recipe must adopt an existing shared map. */
    handler->validity->transition_id=js_ic_new_shape_id(rt);
    JSValue second=JS_NewObjectProto(ctx,proto);
    uintptr_t result=js_ic_store_allocate(ctx,second,handler);CHECK(result>1);
    JSProperty *slot=(JSProperty *)result;CHECK(JS_IsUndefined(slot->u.value));slot->u.value=JS_NewInt32(ctx,2);
    CHECK(JS_VALUE_GET_OBJ(second)->shape==JS_VALUE_GET_OBJ(first)->shape);
    CHECK(JS_VALUE_GET_OBJ(first)->shape->ic_shape_id==id&&handler->validity->transition_id==id);
    CHECK(js_ic_store_allocate(ctx,second,handler)==1); /* already added */
    JS_FreeValue(ctx,first);JS_FreeValue(ctx,second);
    second=JS_NewObjectProto(ctx,proto);
    handler->property_index++;CHECK(js_ic_store_allocate(ctx,second,handler)==1);handler->property_index--;
    CHECK(JS_VALUE_GET_OBJ(second)->shape->prop_count==0);
    JS_VALUE_GET_OBJ(second)->extensible=FALSE;CHECK(js_ic_store_allocate(ctx,second,handler)==1);JS_VALUE_GET_OBJ(second)->extensible=TRUE;
    uint64_t saved=rt->ic_shape_counter;rt->ic_shape_counter=UINT64_MAX;
    result=js_ic_store_allocate(ctx,second,handler);CHECK(result>1&&JS_VALUE_GET_OBJ(second)->shape->ic_shape_id==0);
    CHECK(JS_IsUndefined(((JSProperty *)result)->u.value));rt->ic_shape_counter=saved;
    JS_FreeValue(ctx,second);
    /* Changes to the watched prototype invalidate before any weak use. */
    JSAtom other=JS_NewAtom(ctx,"other");CHECK(JS_SetProperty(ctx,proto,other,JS_NewInt32(ctx,3))==1);
    CHECK(!handler->validity->valid);second=JS_NewObjectProto(ctx,proto);CHECK(js_ic_store_allocate(ctx,second,handler)==1);
    JS_FreeValue(ctx,second);JS_FreeAtom(ctx,other);JS_FreeAtom(ctx,atom);
    JS_FreeValue(ctx,fn);JS_FreeValue(ctx,proto);
}

static void allocation_oom(JSContext *ctx, BOOL keyed)
{
    JSRuntime *rt=ctx->rt;JSValue proto=JS_NewObjectProto(ctx,JS_NULL);
    JSAtom a=JS_NewAtom(ctx,"a"),b=JS_NewAtom(ctx,"b"),x=JS_NewAtom(ctx,"x");
    JSValue fn=eval(ctx,keyed?"(function(o,k,v){o[k]=v;})":"(function(o,v){o.x=v;})"),source=JS_NewObjectProto(ctx,proto);
    CHECK(JS_SetProperty(ctx,source,a,JS_NewInt32(ctx,1))==1);
    CHECK(JS_SetProperty(ctx,source,b,JS_NewInt32(ctx,2))==1);
    JSValue first=JS_NewObjectProto(ctx,proto);
    CHECK(JS_SetProperty(ctx,first,a,JS_NewInt32(ctx,1))==1);
    CHECK(JS_SetProperty(ctx,first,b,JS_NewInt32(ctx,2))==1);
    CHECK(JS_VALUE_GET_OBJ(first)->shape==JS_VALUE_GET_OBJ(source)->shape);
    JSFeedbackVector *feedback=js_ic_feedback_prepare(rt,bytecode(fn));CHECK(feedback);
    JSICStoreObservation observation=js_ic_store_begin(ctx,ic_site_pc(bytecode(fn),0),first,x,keyed);
    CHECK(observation.source);CHECK(JS_SetProperty(ctx,first,x,JS_NewInt32(ctx,3))==1);
    js_ic_store_end(ctx,bytecode(fn),&observation,first,x,1);
    JSICHandler *handler=&feedback->slots[0].monomorphic;CHECK(handler->kind==JS_IC_STORE_TRANSITION);
    JSValue second=JS_NewObjectProto(ctx,proto);
    CHECK(JS_SetProperty(ctx,second,a,JS_NewInt32(ctx,1))==1);
    CHECK(JS_SetProperty(ctx,second,b,JS_NewInt32(ctx,2))==1);
    CHECK(JS_VALUE_GET_OBJ(second)->shape==JS_VALUE_GET_OBJ(source)->shape);
    size_t limit=rt->malloc_ctx.malloc_state.malloc_limit;
    size_t size=JS_VALUE_GET_OBJ(first)->shape->prop_size*sizeof(JSProperty);
    CHECK(size>JS_VALUE_GET_OBJ(second)->shape->prop_size*sizeof(JSProperty));
    JSValue input=JS_NewObjectClass(ctx,token_class);
    CHECK(!JS_IsException(input)&&js_rc(JS_VALUE_GET_OBJ(input))->ref_count==1);
    JSValue key=JS_AtomToValue(ctx,x);
    int key_references=js_rc(JS_VALUE_GET_STRING(key))->ref_count;
    void *held[4096];size_t count=0;JS_SetMemoryLimit(rt,0);
    while(count<countof(held)){void *block=js_malloc_rt(rt,size);if(!block)break;held[count++]=block;}
    CHECK(count<countof(held));
    uint64_t errors=js_ic_test_transition_errors;
    uintptr_t result=js_ic_store_allocate(ctx,second,handler);
    CHECK(result==0&&js_ic_test_transition_errors==errors+1);
    CHECK(JS_HasException(ctx));JSValue exception=JS_GetException(ctx);JS_FreeValue(ctx,exception);
    JSValue args[]={second,keyed?key:input,input};exception=JS_Call(ctx,fn,JS_UNDEFINED,keyed?3:2,args);
    CHECK(JS_IsException(exception));
#ifdef CONFIG_ASM_AARCH64
    CHECK(js_ic_test_transition_errors==errors+2);
#endif
    CHECK(js_rc(JS_VALUE_GET_OBJ(input))->ref_count==1); /* original VM value cleaned once */
    CHECK(js_rc(JS_VALUE_GET_STRING(key))->ref_count==key_references);
    CHECK(JS_HasException(ctx));exception=JS_GetException(ctx);JS_FreeValue(ctx,exception);
    JS_SetMemoryLimit(rt,limit);while(count)js_free_rt(rt,held[--count]);
    CHECK(JS_VALUE_GET_OBJ(second)->shape==JS_VALUE_GET_OBJ(source)->shape);
    CHECK(!JS_HasProperty(ctx,second,x));
    result=js_ic_store_allocate(ctx,second,handler);CHECK(result>1&&JS_IsUndefined(((JSProperty *)result)->u.value));
    /* Optional observation allocation must preserve an existing exception. */
    JS_ThrowTypeError(ctx,"transition observation keeps exception");JSValue pending=rt->current_exception;
    size=sizeof(JSICValidityCell)+sizeof(JSICDependency);count=0;JS_SetMemoryLimit(rt,0);
    while(count<countof(held)){void *block=js_malloc_rt(rt,size);if(!block)break;held[count++]=block;}
    CHECK(count<countof(held));
    observation=js_ic_store_begin(ctx,ic_site_pc(bytecode(fn),0),source,x,keyed);
    CHECK(!observation.source&&!observation.validity);
    CHECK(JS_VALUE_GET_PTR(pending)==JS_VALUE_GET_PTR(rt->current_exception));
    JS_SetMemoryLimit(rt,limit);while(count)js_free_rt(rt,held[--count]);
    exception=JS_GetException(ctx);JS_FreeValue(ctx,exception);
    JS_FreeValue(ctx,key);JS_FreeValue(ctx,input);JS_FreeValue(ctx,second);JS_FreeValue(ctx,first);JS_FreeValue(ctx,source);JS_FreeValue(ctx,fn);JS_FreeValue(ctx,proto);
    JS_FreeAtom(ctx,a);JS_FreeAtom(ctx,b);JS_FreeAtom(ctx,x);
}

static void private_observation(JSContext *ctx)
{
    JSValue proto=JS_NewObjectProto(ctx,JS_NULL),object=JS_NewObjectProto(ctx,proto);
    JSValue fn=eval(ctx,"(function(o,v){o.x=v;})");
    JSAtom a=JS_NewAtom(ctx,"a"),x=JS_NewAtom(ctx,"x");
    CHECK(JS_SetProperty(ctx,object,a,JS_NewInt32(ctx,1))==1);
    CHECK(JS_DefinePropertyValue(ctx,object,a,JS_NewInt32(ctx,2),JS_PROP_WRITABLE|JS_PROP_CONFIGURABLE)==1);
    JSObject *root=JS_VALUE_GET_OBJ(object);CHECK(!root->shape->is_hashed&&js_rc(root->shape)->ref_count==1);
    JSFeedbackVector *feedback=js_ic_feedback_prepare(ctx->rt,bytecode(fn));CHECK(feedback);
    int references=js_rc(JS_VALUE_GET_OBJ(proto))->ref_count;
    JSICStoreObservation observation=js_ic_store_begin(ctx,ic_site_pc(bytecode(fn),0),object,x,FALSE);
    CHECK(observation.source&&observation.source!=root->shape);
    CHECK(observation.source->ic_shape_id==root->shape->ic_shape_id&&js_rc(root->shape)->ref_count==1);
    CHECK(js_rc(JS_VALUE_GET_OBJ(proto))->ref_count==references+1);
    CHECK(JS_SetProperty(ctx,object,x,JS_NewInt32(ctx,3))==1);
    js_ic_store_end(ctx,bytecode(fn),&observation,object,x,1);
    CHECK(feedback->slots[0].monomorphic.kind==JS_IC_STORE_TRANSITION);
    CHECK(js_rc(JS_VALUE_GET_OBJ(proto))->ref_count==references);
    JS_FreeValue(ctx,object);JS_FreeValue(ctx,proto);JS_FreeValue(ctx,fn);JS_FreeAtom(ctx,a);JS_FreeAtom(ctx,x);
}

int main(void)
{
    JSRuntime *rt=JS_NewRuntime();CHECK(rt);JS_SetMaxStackSize(rt,8*1024*1024);
    JSContext *ctx=JS_NewContext(rt);CHECK(ctx);
    transient(ctx,FALSE);transient(ctx,TRUE);semantics(ctx);owners_and_weak_proto(ctx);allocator(ctx);allocation_oom(ctx,FALSE);allocation_oom(ctx,TRUE);private_observation(ctx);
    JS_FreeContext(ctx);JS_FreeRuntime(rt);
    printf("transition IC: %u checks; records=%llu/%llu hits=%llu declines=%llu errors=%llu\n",checks,
        (unsigned long long)js_ic_test_transition_records[0],(unsigned long long)js_ic_test_transition_records[1],
        (unsigned long long)js_ic_test_transition_hits,(unsigned long long)js_ic_test_transition_declines,(unsigned long long)js_ic_test_transition_errors);
    return 0;
}
