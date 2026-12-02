/* Real keyed hits must bypass property lookup, compare the key as well as the
 * layout, preserve receiver/key variants and keep ownership across callbacks. */
#define CONFIG_IC_TEST 1
#include "../quickjs.c"
#include "ic-site-test.h"
#if defined(__unix__) || defined(__APPLE__)
#include <sys/mman.h>
#include <unistd.h>
#endif
static unsigned checks;
#define CHECK(c) do { checks++; if (!(c)) { fprintf(stderr,"keyed IC check %d: %s\n",__LINE__,#c);abort(); } } while(0)
static JSValue eval(JSContext *ctx,const char *s)
{
    JSValue v=JS_Eval(ctx,s,strlen(s),"<ic-keyed>",JS_EVAL_TYPE_GLOBAL);
    if(JS_IsException(v)){JSValue e=JS_GetException(ctx);const char *t=JS_ToCString(ctx,e);fprintf(stderr,"%s\n",t?t:"exception");abort();}
    return v;
}
static JSValue call(JSContext *ctx,JSValue fn,JSValue o,JSValue key)
{ JSValue args[]={o,key};JSValue v=JS_Call(ctx,fn,JS_UNDEFINED,2,args);CHECK(!JS_IsException(v));return v; }
static int number(JSContext *ctx,JSValue v)
{int n;CHECK(!JS_IsException(v)&&JS_ToInt32(ctx,&n,v)==0);JS_FreeValue(ctx,v);return n;}
static void set(JSContext *ctx,JSValue obj,JSAtom key,int n)
{CHECK(JS_SetProperty(ctx,obj,key,JS_NewInt32(ctx,n))==1);}
#ifdef CONFIG_ASM_AARCH64
static JSICFeedbackSlot *site(JSValue fn,BOOL store)
{
    JSFunctionBytecode *b=JS_VALUE_GET_OBJ(fn)->u.func.function_bytecode;CHECK(js_ic_feedback(b));
    for(unsigned i=0;i<js_ic_feedback(b)->slot_count;i++)if(js_ic_feedback(b)->slots[i].kind==(store?JS_IC_STORE_KEYED:JS_IC_LOAD_KEYED))return &js_ic_feedback(b)->slots[i];
    CHECK(0);return NULL;
}
static int site_opcode(JSValue fn,BOOL store)
{
    JSFunctionBytecode *b=JS_VALUE_GET_OBJ(fn)->u.func.function_bytecode;
    uint32_t index=site(fn,store)-js_ic_feedback(b)->slots;
    uint32_t pc=ic_site_pc(b,index);CHECK(pc!=UINT32_MAX);
    return b->byte_code_buf[pc];
}
static void prove(JSContext *ctx,JSValue fn,JSValue receiver,JSValue key,JSObject *holder,JSAtom atom,int expected)
{
    uint32_t *bucket=&holder->shape->hash_table[atom&holder->shape->prop_hash_mask],saved=*bucket;CHECK(saved);
    uint64_t misses=js_ic_test_keyed_misses[0];*bucket=0;
    JSValue v=call(ctx,fn,receiver,key);*bucket=saved;CHECK(number(ctx,v)==expected);CHECK(js_ic_test_keyed_misses[0]==misses);
}
#endif
static void loads(JSContext *ctx)
{
    JSValue o=JS_NewObject(ctx),fn=eval(ctx,"(function(o,k){return o[k];})");
    JSAtom x=JS_NewAtom(ctx,"value"),y=JS_NewAtom(ctx,"second");JSValue a=JS_AtomToValue(ctx,x),b=JS_AtomToValue(ctx,y);
    set(ctx,o,x,41);set(ctx,o,y,42);CHECK(number(ctx,call(ctx,fn,o,a))==41);
#ifdef CONFIG_ASM_AARCH64
    CHECK(site(fn,FALSE)->state==JS_IC_MONOMORPHIC);prove(ctx,fn,o,a,JS_VALUE_GET_OBJ(o),x,41);
#endif
    CHECK(number(ctx,call(ctx,fn,o,b))==42);
#ifdef CONFIG_ASM_AARCH64
    CHECK(site(fn,FALSE)->state==JS_IC_MEGAMORPHIC);prove(ctx,fn,o,a,JS_VALUE_GET_OBJ(o),x,41);prove(ctx,fn,o,b,JS_VALUE_GET_OBJ(o),y,42);
#endif
    JSValue integer=JS_NewInt32(ctx,7);JSAtom seven=__JS_AtomFromUInt32(7);set(ctx,o,seven,47);
    CHECK(number(ctx,call(ctx,fn,o,integer))==47);
#ifdef CONFIG_ASM_AARCH64
    prove(ctx,fn,o,integer,JS_VALUE_GET_OBJ(o),seven,47);
#endif
    for(unsigned i=0;i<12;i++) {
        char name[32];snprintf(name,sizeof(name),"dynamic%u",i);JSAtom atom=JS_NewAtom(ctx,name);JSValue key=JS_AtomToValue(ctx,atom);set(ctx,o,atom,100+i);
        CHECK(number(ctx,call(ctx,fn,o,key))==100+(int)i);
#ifdef CONFIG_ASM_AARCH64
        prove(ctx,fn,o,key,JS_VALUE_GET_OBJ(o),atom,100+i);
#endif
        JS_FreeValue(ctx,key);JS_FreeAtom(ctx,atom);
    }
#ifdef CONFIG_ASM_AARCH64
    CHECK(site(fn,FALSE)->state==JS_IC_MEGAMORPHIC);
#endif
    JS_FreeValue(ctx,a);JS_FreeValue(ctx,b);JS_FreeAtom(ctx,x);JS_FreeAtom(ctx,y);JS_FreeValue(ctx,fn);JS_FreeValue(ctx,o);
}
static void normalization(JSContext *ctx)
{
    static const char *names[]={"","a","value","longer_than_sixteen_characters_123","0","00","01","10","2147483647","2147483648","4294967295","-0","-1","1.0","1e0","0000"};
    JSValue o=JS_NewObject(ctx),fn=eval(ctx,"(function(o,k){return o[k];})");
    for(unsigned i=0;i<countof(names);i++) {
        JSAtom atom=JS_NewAtom(ctx,names[i]);JSValue canonical=JS_AtomToValue(ctx,atom);set(ctx,o,atom,200+i);
        CHECK(number(ctx,call(ctx,fn,o,canonical))==200+(int)i);
        for(unsigned wide=0;wide<2;wide++) {
            size_t len=strlen(names[i]);uint16_t chars[128];CHECK(len<countof(chars));
            for(size_t j=0;j<len;j++)chars[j]=(uint8_t)names[i][j];
            JSString *flat=wide?NULL:js_alloc_string(ctx,len,0);
            if(flat){memcpy(flat->u.str8,names[i],len);flat->u.str8[len]=0;}
            JSValue key=wide?js_new_string16_len(ctx,chars,len):JS_MKPTR(JS_TAG_STRING,flat);
            CHECK(JS_VALUE_GET_STRING(key)->atom_type==0);
#ifdef CONFIG_ASM_AARCH64
            prove(ctx,fn,o,key,JS_VALUE_GET_OBJ(o),atom,200+i);
#else
            CHECK(number(ctx,call(ctx,fn,o,key))==200+(int)i);
#endif
            JS_FreeValue(ctx,key);
        }
        JS_FreeValue(ctx,canonical);JS_FreeAtom(ctx,atom);
    }
    const uint16_t text[]={0xd800,0,0xffff,0x4e2d,0x6587,0xdc00};
    JSValue canonical=js_new_string16_len(ctx,text,countof(text));JSAtom atom=JS_ValueToAtom(ctx,canonical);CHECK(atom);
    set(ctx,o,atom,301);CHECK(number(ctx,call(ctx,fn,o,canonical))==301);
    JSValue clone=js_new_string16_len(ctx,text,countof(text));CHECK(JS_VALUE_GET_STRING(clone)->atom_type==0);
#ifdef CONFIG_ASM_AARCH64
    prove(ctx,fn,o,clone,JS_VALUE_GET_OBJ(o),atom,301);
#else
    CHECK(number(ctx,call(ctx,fn,o,clone))==301);
#endif
    JS_FreeValue(ctx,clone);JS_FreeValue(ctx,canonical);JS_FreeAtom(ctx,atom);
    for(unsigned global=0;global<2;global++) {
        JSValue symbol=JS_NewSymbol(ctx,"symbol-key",global);atom=JS_ValueToAtom(ctx,symbol);CHECK(atom);
        set(ctx,o,atom,400+global);CHECK(number(ctx,call(ctx,fn,o,symbol))==400+(int)global);
#ifdef CONFIG_ASM_AARCH64
        prove(ctx,fn,o,symbol,JS_VALUE_GET_OBJ(o),atom,400+global);
#endif
        JS_FreeValue(ctx,symbol);JS_FreeAtom(ctx,atom);
    }
    JS_FreeValue(ctx,fn);JS_FreeValue(ctx,o);
}

static void prototypes(JSContext *ctx)
{
    JSValue proto=JS_NewObject(ctx),o=JS_NewObjectProto(ctx,proto),fn=eval(ctx,"(function(o,k){return o[k];})");
    JSAtom atom=JS_NewAtom(ctx,"inherited");JSValue key=JS_AtomToValue(ctx,atom);set(ctx,proto,atom,51);
    CHECK(number(ctx,call(ctx,fn,o,key))==51);
#ifdef CONFIG_ASM_AARCH64
    CHECK(site(fn,FALSE)->monomorphic.kind==JS_IC_LOAD_PROTO_FIELD);prove(ctx,fn,o,key,JS_VALUE_GET_OBJ(proto),atom,51);
#endif
    set(ctx,proto,atom,52);CHECK(number(ctx,call(ctx,fn,o,key))==52);
    set(ctx,o,atom,53);CHECK(number(ctx,call(ctx,fn,o,key))==53);CHECK(JS_DeleteProperty(ctx,o,atom,0)==1);CHECK(number(ctx,call(ctx,fn,o,key))==52);
    CHECK(JS_DeleteProperty(ctx,proto,atom,0)==1);JSValue v=call(ctx,fn,o,key);CHECK(JS_IsUndefined(v));JS_FreeValue(ctx,v);
    v=call(ctx,fn,o,key);CHECK(JS_IsUndefined(v));JS_FreeValue(ctx,v);set(ctx,proto,atom,54);CHECK(number(ctx,call(ctx,fn,o,key))==54);
    JS_FreeValue(ctx,key);JS_FreeAtom(ctx,atom);JS_FreeValue(ctx,fn);JS_FreeValue(ctx,o);JS_FreeValue(ctx,proto);
}
static void variants(JSContext *ctx)
{
    JSValue bundle=eval(ctx,"(function(){let o={value:60,method:function(){return this.value;}};let n=0;let k={toString(){n++;return 'value';}};return {o,k,method:function(o,k){return o[k]();},compound:function(o,k){return o[k]+=2;},count:function(){return n;}};})()");
    JSValue o=JS_GetPropertyStr(ctx,bundle,"o"),method=JS_GetPropertyStr(ctx,bundle,"method"),compound=JS_GetPropertyStr(ctx,bundle,"compound"),keyobj=JS_GetPropertyStr(ctx,bundle,"k"),count=JS_GetPropertyStr(ctx,bundle,"count");
    JSAtom ma=JS_NewAtom(ctx,"method"),va=JS_NewAtom(ctx,"value");JSValue mk=JS_AtomToValue(ctx,ma),vk=JS_AtomToValue(ctx,va);
    CHECK(number(ctx,call(ctx,method,o,mk))==60);
#ifdef CONFIG_ASM_AARCH64
    CHECK(site_opcode(method,FALSE)==OP_get_array_el2);prove(ctx,method,o,mk,JS_VALUE_GET_OBJ(o),ma,60);
#endif
    CHECK(number(ctx,call(ctx,compound,o,vk))==62);CHECK(number(ctx,call(ctx,compound,o,vk))==64);
#ifdef CONFIG_ASM_AARCH64
    CHECK(site_opcode(compound,FALSE)==OP_get_array_el3);CHECK(site(compound,TRUE)->monomorphic.kind==JS_IC_STORE_FIELD);
#endif
    CHECK(number(ctx,call(ctx,compound,o,keyobj))==66);CHECK(number(ctx,JS_Call(ctx,count,JS_UNDEFINED,0,NULL))==1);
    JS_FreeValue(ctx,mk);JS_FreeValue(ctx,vk);JS_FreeAtom(ctx,ma);JS_FreeAtom(ctx,va);
    JS_FreeValue(ctx,o);JS_FreeValue(ctx,method);JS_FreeValue(ctx,compound);JS_FreeValue(ctx,keyobj);JS_FreeValue(ctx,count);JS_FreeValue(ctx,bundle);
}
static void getters(JSContext *ctx)
{
    JSValue o=eval(ctx,"({value:71,get accessor(){return this.value;}})"),fn=eval(ctx,"(function(o,k){return o[k];})");
    JSAtom a=JS_NewAtom(ctx,"accessor");JSValue key=JS_AtomToValue(ctx,a);
    CHECK(number(ctx,call(ctx,fn,o,key))==71);
#ifdef CONFIG_ASM_AARCH64
    CHECK(site(fn,FALSE)->monomorphic.kind==JS_IC_LOAD_GETTER);prove(ctx,fn,o,key,JS_VALUE_GET_OBJ(o),a,71);
#endif
    CHECK(JS_DefinePropertyGetSet(ctx,o,a,eval(ctx,"(function(){return this.value+1;})"),JS_UNDEFINED,JS_PROP_CONFIGURABLE)==1);
    CHECK(number(ctx,call(ctx,fn,o,key))==72);
#ifdef CONFIG_ASM_AARCH64
    prove(ctx,fn,o,key,JS_VALUE_GET_OBJ(o),a,72);
#endif
    JS_FreeValue(ctx,key);JS_FreeAtom(ctx,a);JS_FreeValue(ctx,fn);JS_FreeValue(ctx,o);
}
static JSClassID value_class;
static unsigned finalized;
static JSObject *store_receiver,*last_created;
static unsigned store_index;
static BOOL checking_publication;
static void value_finalizer(JSRuntime *rt,JSValue value)
{
    finalized++;
    if(checking_publication) {
        JSValue current=store_receiver->prop[store_index].u.value;
        CHECK(JS_IsObject(current)&&JS_VALUE_GET_OBJ(current)==last_created);
        CHECK(JS_VALUE_GET_OBJ(value)!=last_created);
    }
}
static JSValue make_value(JSContext *ctx,JSValueConst self,int argc,JSValueConst *argv)
{
    JSValue v=JS_NewObjectProtoClass(ctx,JS_NULL,value_class);CHECK(!JS_IsException(v));last_created=JS_VALUE_GET_OBJ(v);return v;
}
static JSValue make_key(JSContext *ctx,JSValueConst self,int argc,JSValueConst *argv)
{
    JSValue v=JS_NewString(ctx,"value");CHECK(!JS_IsException(v)&&JS_VALUE_GET_STRING(v)->atom_type==0);return v;
}
static void stores_and_lifetimes(JSContext *ctx)
{
    JS_NewClassID(&value_class);JSClassDef def={.class_name="KeyedValueProbe",.finalizer=value_finalizer};CHECK(JS_NewClass(ctx->rt,value_class,&def)==0);
    JSValue global=JS_GetGlobalObject(ctx);
    CHECK(JS_SetPropertyStr(ctx,global,"makeKey",JS_NewCFunction(ctx,make_key,"makeKey",0))==1);
    CHECK(JS_SetPropertyStr(ctx,global,"makeValue",JS_NewCFunction(ctx,make_value,"makeValue",0))==1);JS_FreeValue(ctx,global);
    JSValue o=JS_NewObject(ctx),fn=eval(ctx,"(function(o){o[makeKey()]=makeValue();})");
    JSAtom atom=JS_NewAtom(ctx,"value");set(ctx,o,atom,1);CHECK(JS_PreventExtensions(ctx,o)==1);
    JSValue v=JS_Call(ctx,fn,JS_UNDEFINED,1,&o);CHECK(!JS_IsException(v));JS_FreeValue(ctx,v);
    CHECK(finalized==0);store_receiver=JS_VALUE_GET_OBJ(o);
    JSProperty *property;JSShapeProperty *descriptor=find_own_property(&property,store_receiver,atom);CHECK(descriptor);
    store_index=descriptor-get_shape_prop(store_receiver->shape);checking_publication=TRUE;
#ifdef CONFIG_ASM_AARCH64
    CHECK(site(fn,TRUE)->monomorphic.kind==JS_IC_STORE_FIELD);
    uint64_t misses=js_ic_test_keyed_misses[1];
    uint32_t *bucket=&store_receiver->shape->hash_table[atom&store_receiver->shape->prop_hash_mask],saved=*bucket;CHECK(saved);*bucket=0;
#endif
    for(unsigned i=0;i<8;i++){v=JS_Call(ctx,fn,JS_UNDEFINED,1,&o);CHECK(!JS_IsException(v));JS_FreeValue(ctx,v);}
#ifdef CONFIG_ASM_AARCH64
    *bucket=saved;CHECK(js_ic_test_keyed_misses[1]==misses);
#endif
    CHECK(finalized==8);checking_publication=FALSE;JS_FreeValue(ctx,o);CHECK(finalized==9);
    JS_FreeAtom(ctx,atom);JS_FreeValue(ctx,fn);
    v=eval(ctx,"(function(){let count=0,o={value:1},key={toString(){count++;return 'value';}};o[key]=3;let a=o[key];o[key]+=4;if(count!==3||a!==3||o.value!==7)throw Error('conversion count');Object.defineProperty(o,'value',{writable:false});let caught=0;for(let i=0;i<2;i++){try{(function(){'use strict';o[key]=8;})();}catch(e){if(!(e instanceof TypeError))throw e;caught++;}}if(caught!==2||count!==5||o.value!==7)throw Error('strict store');let k={toString(){throw Error('must not convert');}};try{null[k];throw Error('null accepted');}catch(e){if(!(e instanceof TypeError))throw e;}return 1;})()");
    CHECK(number(ctx,v)==1);
}

static void arrays_and_intrinsics(JSContext *ctx)
{
    JSValue fn=eval(ctx,"(function(o,k){return o[k];})"),array=eval(ctx,"[11,12,13]"),view=eval(ctx,"new Uint8Array(7)");
    JSAtom length=JS_NewAtom(ctx,"length");JSValue key=JS_AtomToValue(ctx,length);
    CHECK(number(ctx,call(ctx,fn,array,key))==3);CHECK(number(ctx,call(ctx,fn,view,key))==7);
#ifdef CONFIG_ASM_AARCH64
    uint64_t misses=js_ic_test_keyed_misses[0];CHECK(number(ctx,call(ctx,fn,view,key))==7);CHECK(js_ic_test_keyed_misses[0]==misses);
#endif
    JSValue v=eval(ctx,"(function(){let a=[1,2,3],t=new Int16Array(3);for(let i=0;i<3;i++){a[i]+=1;t[i]=i+10;}if(a.join(',')!=='2,3,4'||t[0]!==10||t[2]!==12)throw Error('elements');let p={2:17},o=Object.create(p);if(o[2]!==17)throw Error('indexed prototype');delete a[1];Object.getPrototypeOf(a)[1]=99;try{if(a[1]!==99)throw Error('hole');}finally{delete Object.getPrototypeOf(a)[1];}return 1;})()");CHECK(number(ctx,v)==1);
    JS_FreeValue(ctx,key);JS_FreeAtom(ctx,length);JS_FreeValue(ctx,array);JS_FreeValue(ctx,view);JS_FreeValue(ctx,fn);
}

static void collisions_and_gc(JSContext *ctx)
{
    JSValue fn=eval(ctx,"(function(o,k){return o[k];})"),o=JS_NewObject(ctx);
    JSAtom atom=JS_NewAtom(ctx,"collision-key-0123456789");JSValue key=JS_AtomToValue(ctx,atom);
    set(ctx,o,atom,701);CHECK(number(ctx,call(ctx,fn,o,key))==701);
    /* Every atom shares a bucket, including global symbols and unequal strings.
     * A hit must survive the whole chain without allocating/interning the key. */
    JSValue clone=JS_NewString(ctx,"collision-key-0123456789");
    unsigned old_size=ctx->rt->atom_hash_size;CHECK(JS_ResizeAtomHash(ctx->rt,1)==0);
#ifdef CONFIG_ASM_AARCH64
    prove(ctx,fn,o,clone,JS_VALUE_GET_OBJ(o),atom,701);
#else
    CHECK(number(ctx,call(ctx,fn,o,clone))==701);
#endif
    CHECK(JS_ResizeAtomHash(ctx->rt,old_size)==0);JS_FreeValue(ctx,clone);JS_FreeValue(ctx,o);
    /* Keep the feedback site alive while prototype holders die in cycles. */
    for(unsigned i=0;i<96;i++) {
        JSValue proto=JS_NewObject(ctx);o=JS_NewObjectProto(ctx,proto);set(ctx,proto,atom,800+i);
        CHECK(JS_SetPropertyStr(ctx,proto,"cycle",JS_DupValue(ctx,proto))==1);
        CHECK(number(ctx,call(ctx,fn,o,key))==800+(int)i);
        JS_FreeValue(ctx,o);JS_FreeValue(ctx,proto);JS_RunGC(ctx->rt);
        o=JS_NewObject(ctx);set(ctx,o,atom,900+i);CHECK(number(ctx,call(ctx,fn,o,key))==900+(int)i);JS_FreeValue(ctx,o);
    }
    JS_FreeValue(ctx,key);JS_FreeAtom(ctx,atom);JS_FreeValue(ctx,fn);
}

static JSValue raw_key(JSContext *ctx,const uint16_t *text,unsigned len,BOOL wide)
{
    JSString *p=js_alloc_string(ctx,len,wide);CHECK(p);
    if(wide)memcpy(p->u.str16,text,len*2);
    else {for(unsigned i=0;i<len;i++)p->u.str8[i]=text[i];p->u.str8[len]=0;}
    return JS_MKPTR(JS_TAG_STRING,p);
}
static void comparison_boundaries(JSContext *ctx)
{
#if defined(__unix__) || defined(__APPLE__)
    const unsigned lengths[2][6]={{3,11,19,27,35,67},{2,6,10,14,18,34}};
    long page=sysconf(_SC_PAGESIZE);CHECK(page>0);
    JSValue fn=eval(ctx,"(function(o,k){return o[k];})");
    for(unsigned stored_wide=0;stored_wide<2;stored_wide++)for(unsigned key_wide=0;key_wide<2;key_wide++)for(unsigned c=0;c<6;c++) {
        unsigned len=lengths[key_wide][c],n=1;uint16_t text[4][80];JSAtom atoms[4];JSValue keys[4];
        for(unsigned i=0;i<len;i++)text[0][i]='a'+i%23;
        text[0][0]='!'+stored_wide*2+key_wide;text[0][1]='A'+c*4+stored_wide*2+key_wide;
        unsigned positions[]={0,len/2,len-1};
        for(unsigned i=0;i<countof(positions);i++) {
            if(i&&positions[i]==positions[i-1])continue;
            memcpy(text[n],text[0],len*2);text[n][positions[i]]='^';n++;
        }
        JSValue o=JS_NewObject(ctx);
        for(unsigned i=0;i<n;i++) {
            JSValue str=raw_key(ctx,text[i],len,stored_wide);atoms[i]=JS_ValueToAtom(ctx,str);CHECK(atoms[i]);JS_FreeValue(ctx,str);
            keys[i]=JS_AtomToValue(ctx,atoms[i]);CHECK(JS_VALUE_GET_STRING(keys[i])->is_wide_char==stored_wide);
            set(ctx,o,atoms[i],1000+i);
        }
        for(unsigned i=0;i<n;i++)CHECK(number(ctx,call(ctx,fn,o,keys[i]))==1000+(int)i);
        unsigned old_size=ctx->rt->atom_hash_size;CHECK(JS_ResizeAtomHash(ctx->rt,1)==0);
        uint8_t *map=mmap(NULL,page*2,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANON,-1,0);CHECK(map!=MAP_FAILED);
        CHECK(mprotect(map+page,page,PROT_NONE)==0);
        size_t bytes=offsetof(JSString,u)+(key_wide?2*len:len+1);
        JSString *flat=(JSString *)(map+page-bytes);CHECK(((uintptr_t)flat&7)==0);
        JSString header={0};header.len=len;header.is_wide_char=key_wide;
        memcpy(flat,&header,offsetof(JSString,u));__js_rc(flat)->ref_count=1;
        /* This fixture owns the mapping. JS_Call borrows its last reference;
         * a hit must neither intern it nor transfer it into feedback metadata. */
        JSValue key=JS_MKPTR(JS_TAG_STRING,flat);
        for(unsigned i=0;i<n;i++) {
            if(key_wide)memcpy(flat->u.str16,text[i],len*2);
            else {for(unsigned j=0;j<len;j++)flat->u.str8[j]=text[i][j];flat->u.str8[len]=0;}
#ifdef CONFIG_ASM_AARCH64
            prove(ctx,fn,o,key,JS_VALUE_GET_OBJ(o),atoms[i],1000+i);
#else
            CHECK(number(ctx,call(ctx,fn,o,key))==1000+(int)i);
#endif
            CHECK(__js_rc(flat)->ref_count==1&&flat->atom_type==0);
        }
        CHECK(munmap(map,page*2)==0);CHECK(JS_ResizeAtomHash(ctx->rt,old_size)==0);
        for(unsigned i=0;i<n;i++){JS_FreeValue(ctx,keys[i]);JS_FreeAtom(ctx,atoms[i]);}JS_FreeValue(ctx,o);
    }
    JS_FreeValue(ctx,fn);
#endif
}

static void keyed_layouts(JSContext *ctx)
{
#ifdef CONFIG_ASM_AARCH64
    JSValue fn=eval(ctx,"(function(o,k){return o[k];})"),poly=eval(ctx,"(function(o,k){return o[k];})"),store=eval(ctx,"(function(o,k,v){o[k]=v;})"),roots[4];
    JSAtom a=JS_NewAtom(ctx,"value"),b=JS_NewAtom(ctx,"other");JSValue key=JS_AtomToValue(ctx,a),other=JS_AtomToValue(ctx,b);
    for(unsigned i=0;i<4;i++) {
        roots[i]=JS_NewObject(ctx);char name[32];snprintf(name,sizeof(name),"layout%u",i);
        CHECK(JS_SetPropertyStr(ctx,roots[i],name,JS_NewInt32(ctx,0))==1);set(ctx,roots[i],a,1100+i);set(ctx,roots[i],b,1200+i);CHECK(JS_PreventExtensions(ctx,roots[i])==1);
        CHECK(number(ctx,call(ctx,poly,roots[i],key))==1100+(int)i);
    }
    CHECK(site(poly,FALSE)->state==JS_IC_POLYMORPHIC&&site(poly,FALSE)->count==4);
    for(unsigned i=0;i<4;i++)prove(ctx,poly,roots[i],key,JS_VALUE_GET_OBJ(roots[i]),a,1100+i);
    for(unsigned i=0;i<2;i++)CHECK(number(ctx,call(ctx,fn,roots[i],key))==1100+(int)i);
    CHECK(site(fn,FALSE)->state==JS_IC_POLYMORPHIC&&site(fn,FALSE)->count==2);
    CHECK(number(ctx,call(ctx,fn,roots[1],other))==1201);
    CHECK(site(fn,FALSE)->state==JS_IC_MEGAMORPHIC&&!site(fn,FALSE)->count&&!site(fn,FALSE)->polymorphic);
    prove(ctx,fn,roots[0],key,JS_VALUE_GET_OBJ(roots[0]),a,1100);prove(ctx,fn,roots[1],other,JS_VALUE_GET_OBJ(roots[1]),b,1201);
    for(unsigned i=0;i<3;i++) {
        JSValue args[]={roots[i==2?1:i],i==2?other:key,JS_NewInt32(ctx,1300+i)};
        JSValue v=JS_Call(ctx,store,JS_UNDEFINED,3,args);CHECK(!JS_IsException(v));JS_FreeValue(ctx,v);
        if(i==1)CHECK(site(store,TRUE)->state==JS_IC_POLYMORPHIC&&site(store,TRUE)->count==2);
    }
    CHECK(site(store,TRUE)->state==JS_IC_MEGAMORPHIC);
    for(unsigned i=0;i<2;i++) {
        JSObject *o=JS_VALUE_GET_OBJ(roots[i]);JSAtom atom=i?b:a;JSValue k=i?other:key;
        uint32_t *bucket=&o->shape->hash_table[atom&o->shape->prop_hash_mask],saved=*bucket;CHECK(saved);*bucket=0;
        uint64_t misses=js_ic_test_keyed_misses[1];JSValue args[]={roots[i],k,JS_NewInt32(ctx,1400+i)};
        JSValue v=JS_Call(ctx,store,JS_UNDEFINED,3,args);*bucket=saved;CHECK(!JS_IsException(v));JS_FreeValue(ctx,v);
        CHECK(js_ic_test_keyed_misses[1]==misses);CHECK(number(ctx,JS_GetProperty(ctx,roots[i],atom))==1400+(int)i);
    }
    for(unsigned i=0;i<4;i++)JS_FreeValue(ctx,roots[i]);
    JS_FreeValue(ctx,fn);JS_FreeValue(ctx,poly);JS_FreeValue(ctx,store);JS_FreeValue(ctx,key);JS_FreeValue(ctx,other);JS_FreeAtom(ctx,a);JS_FreeAtom(ctx,b);
#endif
}
static void keyed_name_oom(void)
{
    for(unsigned store=0;store<2;store++) {
        JSRuntime *rt=JS_NewRuntime();CHECK(rt);JSContext *ctx=JS_NewContext(rt);CHECK(ctx&&!rt->ic_mega);
        JSAtom a=JS_NewAtom(ctx,"keyed-state-a"),b=JS_NewAtom(ctx,"keyed-state-b");CHECK(a&&b);
        JSICFeedbackSlot slot={.kind=store?JS_IC_STORE_KEYED:JS_IC_LOAD_KEYED};
        JSICHandler h={.shape_id=1,.key=a,.class_id=JS_CLASS_OBJECT,.kind=store?JS_IC_STORE_FIELD:JS_IC_LOAD_FIELD};
        js_ic_feedback_record(rt,&slot,&h);CHECK(slot.state==JS_IC_MONOMORPHIC&&slot.count==1);
        CHECK(js_rc(rt->atom_array[a])->ref_count==2);h.key=b;
        JS_ThrowTypeError(ctx,"keyed promotion keeps pending exception");JSValue pending=rt->current_exception;
        size_t limit=rt->malloc_ctx.malloc_state.malloc_limit;JS_SetMemoryLimit(rt,0);
        js_ic_feedback_record(rt,&slot,&h);JS_SetMemoryLimit(rt,limit);
        CHECK(slot.state==JS_IC_GENERIC&&!slot.count&&!slot.polymorphic&&!rt->ic_mega);
        CHECK(JS_VALUE_GET_TAG(rt->current_exception)==JS_VALUE_GET_TAG(pending)&&JS_VALUE_GET_PTR(rt->current_exception)==JS_VALUE_GET_PTR(pending));
        CHECK(js_rc(rt->atom_array[a])->ref_count==1&&js_rc(rt->atom_array[b])->ref_count==1);
        JSValue e=JS_GetException(ctx);JS_FreeValue(ctx,e);js_ic_feedback_clear_slot(rt,&slot);
        JS_FreeAtom(ctx,a);JS_FreeAtom(ctx,b);JS_FreeContext(ctx);JS_FreeRuntime(rt);
    }
}

int main(void)
{
    JSRuntime *rt=JS_NewRuntime();CHECK(rt);JSContext *ctx=JS_NewContext(rt);CHECK(ctx);
    loads(ctx);normalization(ctx);prototypes(ctx);variants(ctx);getters(ctx);stores_and_lifetimes(ctx);arrays_and_intrinsics(ctx);collisions_and_gc(ctx);comparison_boundaries(ctx);keyed_layouts(ctx);keyed_name_oom();
    JS_RunGC(rt);JS_FreeContext(ctx);JS_FreeRuntime(rt);printf("keyed IC: %u checks passed\n",checks);return 0;
}
