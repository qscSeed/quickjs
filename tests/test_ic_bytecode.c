/* End-to-end encoding checks: real parser/optimizer, control flow, debug PCs,
 * serialization, endian conversion and ROM input. No synthetic op stream. */
#include "../quickjs.c"
#include "ic-site-test.h"
static unsigned checks;
#define CHECK(c) do { checks++; if (!(c)) { \
    fprintf(stderr,"feedback bytecode check %d: %s\n",__LINE__,#c); abort(); \
} } while (0)
static JSValue eval(JSContext *ctx, const char *source)
{
    JSValue v=JS_Eval(ctx,source,strlen(source),"feedback-layout.js",JS_EVAL_TYPE_GLOBAL);
    if(JS_IsException(v)) { JSValue e=JS_GetException(ctx);const char *s=JS_ToCString(ctx,e);fprintf(stderr,"%s\n",s?s:"exception");abort(); }
    return v;
}
static JSFunctionBytecode *code(JSValue fn)
{ CHECK(JS_IsObject(fn));return JS_VALUE_GET_OBJ(fn)->u.func.function_bytecode; }
static void answer(JSContext *ctx,JSValue v,int n)
{ int actual;CHECK(!JS_IsException(v));CHECK(JS_ToInt32(ctx,&actual,v)==0&&actual==n);JS_FreeValue(ctx,v); }
static void inspect(JSContext *ctx,JSFunctionBytecode *b)
{
    uint8_t *boundaries=js_mallocz(ctx,(size_t)b->byte_code_len+1);
    unsigned count=0;
    CHECK(boundaries);
    for(int pc=0;pc<b->byte_code_len;) {
        int op=b->byte_code_buf[pc];CHECK(op>0&&op<OP_COUNT);
        int length=short_opcode_info(op).size;
        CHECK(length>0&&length<=b->byte_code_len-pc);boundaries[pc]=1;
        if(js_ic_opcode_kind(op)!=JS_IC_NONE) {
            CHECK(length==legacy_short_opcode_info(op).size+4);
            CHECK(get_u32(b->byte_code_buf+pc+length-4)==count++);
        }
        pc+=length;
    }
    boundaries[b->byte_code_len]=1;
    for(int pc=0;pc<b->byte_code_len;) {
        const JSOpCode *oi=&short_opcode_info(b->byte_code_buf[pc]);
        int base=pc+1;int64_t target=-1;
        switch(oi->fmt) {
        case OP_FMT_label8:target=base+(int8_t)b->byte_code_buf[base];break;
        case OP_FMT_label16:target=base+(int16_t)get_u16(b->byte_code_buf+base);break;
        case OP_FMT_atom_label_u8:case OP_FMT_atom_label_u16:base+=4; /* fall through */
        case OP_FMT_label:case OP_FMT_label_u16:target=base+(int32_t)get_u32(b->byte_code_buf+base);break;
        default:break;
        }
        if(target!=-1)CHECK(target>=0&&target<=b->byte_code_len&&boundaries[target]);
        pc+=oi->size;
    }
    if(count) {
        JSFeedbackVector *v=js_ic_feedback_prepare(ctx->rt,b);
        CHECK(v&&v->slot_count==count);
        CHECK(v->allocation_size==offsetof(JSFeedbackVector,slots)+count*sizeof(JSICFeedbackSlot));
        for(unsigned i=0;i<count;i++)CHECK(js_ic_feedback_find(v,ic_site_pc(b,i))==v->slots+i);
    }
    js_free(ctx,boundaries);
}
static void branches(JSContext *ctx)
{
    /* Cross both compact-branch boundaries with many property sites. */
    for(unsigned n=1;n<=8192;n*=8) {
        DynBuf src;js_dbuf_init(ctx,&src);
        dbuf_printf(&src,"(function(flag,o){var sum=0;try{if(flag){");
        for(unsigned i=0;i<n;i++)dbuf_printf(&src,"sum+=o.x;\n");
        dbuf_printf(&src,"}else{sum=3;}for(var j=0;j<3;j++){sum+=o.x;}"
            "if(flag===2)throw 5;}catch(e){sum+=e;}finally{sum+=o.x;}"
            "switch(flag){case 0:sum+=o.x;break;case 2:sum+=o.x;}return sum;})");
        CHECK(!dbuf_error(&src));dbuf_putc(&src,0);
        JSValue fn=eval(ctx,(char *)src.buf);inspect(ctx,code(fn));
        JSValue obj=JS_NewObject(ctx);CHECK(JS_SetPropertyStr(ctx,obj,"x",JS_NewInt32(ctx,2))==1);
        for(int flag=0;flag<3;flag++) {
            JSValue args[]={JS_NewInt32(ctx,flag),obj};
            answer(ctx,JS_Call(ctx,fn,JS_UNDEFINED,2,args),flag?2*n+8+(flag==2?7:0):13);
        }
        JS_FreeValue(ctx,obj);JS_FreeValue(ctx,fn);dbuf_free(&src);
    }
    JSValue fn=eval(ctx,"(function(o,k){o[k]();o.x();o[k]++;o[k]**=2;o.x++;o[k]=o.x;return o.length;})");
    inspect(ctx,code(fn));JS_FreeValue(ctx,fn);
    answer(ctx,eval(ctx,"(function(){var o={x:3},k='x';o[k]++;o[k]**=2;return o[k];})()"),16);
    /* with uses atom+relative-offset encoding; finally uses gosub/ret. */
    answer(ctx,eval(ctx,"(function(o){var n=0;with(o){try{n=x;x=7;}finally{n+=o.x;}}return n;})({x:3})"),10);
}
static void mapping_boundaries(JSContext *ctx)
{
    /* Real linear functions straddle the 256-entry inline-map boundary. */
    for(int large=0;large<2;large++) {
        DynBuf src;js_dbuf_init(ctx,&src);dbuf_printf(&src,"(function(o){");
        for(int i=0;i<36;i++)dbuf_printf(&src,"o.x;");
        dbuf_printf(&src,"return %d;})",large?128:8);dbuf_putc(&src,0);
        JSValue fn=eval(ctx,(char *)src.buf);JSFunctionBytecode *b=code(fn);
        CHECK(b->byte_code_len-36*4==255+large);inspect(ctx,b);
        JSValue obj=JS_NewObject(ctx);CHECK(JS_SetPropertyStr(ctx,obj,"x",JS_NewInt32(ctx,1))==1);
        answer(ctx,JS_Call(ctx,fn,JS_UNDEFINED,1,&obj),large?128:8);
        JS_FreeValue(ctx,obj);JS_FreeValue(ctx,fn);dbuf_free(&src);
    }
}
typedef struct WriterAllocation {
    JSContext *ctx;
    unsigned remaining;
} WriterAllocation;
static void *writer_realloc(void *opaque,void *ptr,size_t size)
{
    WriterAllocation *a=opaque;
    if(!size) { js_free(a->ctx,ptr);return NULL; }
    if(!a->remaining)return NULL;
    a->remaining--;
    return js_realloc(a->ctx,ptr,size);
}
static void writer_chunks(JSContext *ctx)
{
    DynBuf source,raw;js_dbuf_init(ctx,&source);js_dbuf_init(ctx,&raw);
    /* An opcode-looking byte and 0xff are operand data, even in tiny chunks. */
    dbuf_printf(&source,"(function(o,k){var marker=%d;if(marker){o.x;o[k];}o[k]=marker;return o.length;})",
                (int32_t)(UINT32_C(0xff340000)|OP_get_field));dbuf_putc(&source,0);
    JSValue fn=eval(ctx,(char *)source.buf);JSFunctionBytecode *b=code(fn);inspect(ctx,b);
    for(int pc=0;pc<b->byte_code_len;) {
        int op=b->byte_code_buf[pc];
        dbuf_put(&raw,b->byte_code_buf+pc,legacy_short_opcode_info(op).size);
        pc+=short_opcode_info(op).size;
    }
    CHECK(!dbuf_error(&raw));
    for(unsigned chunk=1;chunk<=17;chunk++) {
        DynBuf out,metadata;js_dbuf_init(ctx,&out);js_dbuf_init(ctx,&metadata);JSBytecodeWriter w={.out=&out,.metadata=&metadata};
        for(size_t pos=0;pos<raw.size;) {
            size_t count=raw.size-pos<chunk?raw.size-pos:chunk;
            js_bc_put(&w,raw.buf+pos,count);pos+=count;
        }
        CHECK(!dbuf_error(&out)&&!w.remaining);
        CHECK(w.feedback_count==js_ic_feedback(b)->slot_count);
        CHECK(out.size==(size_t)b->byte_code_len&&!memcmp(out.buf,b->byte_code_buf,out.size));
        CHECK(metadata.size==js_ic_metadata_size(b->ic_slot_count));
        CHECK(!memcmp(metadata.buf,b->byte_code_buf+b->byte_code_len,metadata.size));
        dbuf_free(&out);dbuf_free(&metadata);
    }
    unsigned failures=0,successes=0;
    for(unsigned budget=0;budget<32;budget++) {
        WriterAllocation a={ctx,budget};DynBuf out,metadata;dbuf_init2(&out,&a,writer_realloc);dbuf_init2(&metadata,&a,writer_realloc);
        JSBytecodeWriter w={.out=&out,.metadata=&metadata};
        for(size_t i=0;i<raw.size;i++)js_bc_putc(&w,raw.buf[i]);
        if(dbuf_error(&out)) {
            failures++;size_t before=out.size;uint32_t slots=w.feedback_count;
            js_bc_putc(&w,0xff);js_bc_put_u16(&w,0xffff);js_bc_put_u32(&w,0xffffffff);
            js_bc_put(&w,raw.buf,raw.size);
            CHECK(out.size==before&&w.feedback_count==slots);
        } else {
            successes++;CHECK(!w.remaining);
            CHECK(out.size==(size_t)b->byte_code_len&&!memcmp(out.buf,b->byte_code_buf,out.size));
            CHECK(metadata.size==js_ic_metadata_size(b->ic_slot_count));
            CHECK(!memcmp(metadata.buf,b->byte_code_buf+b->byte_code_len,metadata.size));
        }
        dbuf_free(&out);dbuf_free(&metadata);
    }
    CHECK(failures&&successes);
    dbuf_free(&source);dbuf_free(&raw);JS_FreeValue(ctx,fn);
}
static void debug_and_roundtrip(JSContext *ctx)
{
    JSValue fn=eval(ctx,"(function(o){\n o.x;\n o.y;\n return o.z;\n})");
    JSFunctionBytecode *b=code(fn);inspect(ctx,b);
    JSFeedbackVector *v=js_ic_feedback(b);CHECK(v&&v->slot_count==3);
    for(unsigned i=0;i<3;i++) {
        int col;CHECK(find_line_num(ctx,b,ic_site_pc(b,i),&col)==(int)i+2);
        CHECK(col==(i==2?10:3)); /* position of the '.' in each source property access */
    }
    size_t length;JSValue bytecode=JS_MKPTR(JS_TAG_FUNCTION_BYTECODE,b);
    uint8_t *wire=JS_WriteObject(ctx,&length,bytecode,JS_WRITE_OBJ_BYTECODE);
    CHECK(wire&&wire[0]==BC_VERSION);
    uint8_t *original=js_malloc(ctx,b->byte_code_len);CHECK(original);memcpy(original,b->byte_code_buf,b->byte_code_len);
    bc_byte_swap(b->byte_code_buf,b->byte_code_len);bc_byte_swap(b->byte_code_buf,b->byte_code_len);
    CHECK(!memcmp(original,b->byte_code_buf,b->byte_code_len));js_free(ctx,original);
    for(int rom=0;rom<2;rom++) {
        JSValue copy=JS_ReadObject(ctx,wire,length,JS_READ_OBJ_BYTECODE|(rom?JS_READ_OBJ_ROM_DATA:0));
        CHECK(!JS_IsException(copy));JSFunctionBytecode *loaded=JS_VALUE_GET_PTR(copy);
        CHECK(js_ic_feedback(loaded)==NULL);inspect(ctx,loaded);
        CHECK(!memcmp(b->byte_code_buf,loaded->byte_code_buf,b->byte_code_len));
        JS_FreeValue(ctx,copy);
    }
    wire[0]=5;JSValue old=JS_ReadObject(ctx,wire,length,JS_READ_OBJ_BYTECODE);
    CHECK(JS_IsException(old));JSValue error=JS_GetException(ctx);const char *s=JS_ToCString(ctx,error);
    CHECK(s&&strstr(s,"version"));JS_FreeCString(ctx,s);JS_FreeValue(ctx,error);
    js_free(ctx,wire);JS_FreeValue(ctx,fn);
}
static void true_rom(JSContext *ctx)
{
    JS_SetStripInfo(ctx->rt,JS_STRIP_DEBUG);
    JSValue fn=eval(ctx,"(function(){return ({length:3}).length;})");
    JS_SetStripInfo(ctx->rt,0);
    JSFunctionBytecode *b=code(fn);CHECK(!b->has_debug);
    size_t length;uint8_t *wire=JS_WriteObject(ctx,&length,
        JS_MKPTR(JS_TAG_FUNCTION_BYTECODE,b),JS_WRITE_OBJ_BYTECODE);
    CHECK(wire);uint8_t *saved=js_malloc(ctx,length);CHECK(saved);memcpy(saved,wire,length);
    JSValue copy=JS_ReadObject(ctx,wire,length,JS_READ_OBJ_BYTECODE|JS_READ_OBJ_ROM_DATA);
    CHECK(!JS_IsException(copy));JSFunctionBytecode *loaded=JS_VALUE_GET_PTR(copy);
    CHECK(loaded->read_only_bytecode);
    CHECK(loaded->byte_code_buf>=wire&&loaded->byte_code_buf+loaded->byte_code_len<=wire+length);
    inspect(ctx,loaded);answer(ctx,JS_EvalFunction(ctx,copy),3);
    CHECK(!memcmp(saved,wire,length));
    js_free(ctx,saved);js_free(ctx,wire);JS_FreeValue(ctx,fn);
}
int main(void)
{
    JSRuntime *rt=JS_NewRuntime();CHECK(rt);JSContext *ctx=JS_NewContext(rt);CHECK(ctx);
    branches(ctx);mapping_boundaries(ctx);writer_chunks(ctx);debug_and_roundtrip(ctx);true_rom(ctx);JS_FreeContext(ctx);JS_FreeRuntime(rt);
    printf("feedback bytecode: %u checks passed\n",checks);return 0;
}
