/* Compiler-owned slot kinds survive serialization; lazy allocation never
 * reads an instruction byte. Corrupt wire kinds/indices fail before use. */
#include "../quickjs.c"
#include "ic-site-test.h"
#ifndef _WIN32
#include <sys/mman.h>
#include <unistd.h>
#endif
static unsigned checks;
#define CHECK(c) do { checks++; if (!(c)) { fprintf(stderr,"IC metadata check %d: %s\n",__LINE__,#c);abort(); } } while (0)
static JSValue compile(JSContext *ctx)
{
    JS_SetStripInfo(ctx->rt,JS_STRIP_DEBUG);
    const char *src="(function(o,k,v){o.length;o[k];o.length=v;o[k]=v;return o.length;})";
    JSValue fn=JS_Eval(ctx,src,strlen(src),"<ic-metadata>",JS_EVAL_TYPE_GLOBAL);
    JS_SetStripInfo(ctx->rt,0);CHECK(!JS_IsException(fn));return fn;
}
static JSFunctionBytecode *code(JSValue fn)
{ CHECK(JS_IsObject(fn));return JS_VALUE_GET_OBJ(fn)->u.func.function_bytecode; }
static void reject(JSContext *ctx,const uint8_t *wire,size_t length)
{
    JSValue v=JS_ReadObject(ctx,wire,length,JS_READ_OBJ_BYTECODE);
    CHECK(JS_IsException(v));JSValue error=JS_GetException(ctx);CHECK(JS_IsError(ctx,error));JS_FreeValue(ctx,error);
}
static void packed_and_lazy(JSContext *ctx)
{
    JSValue fn=compile(ctx);JSFunctionBytecode *b=code(fn);
    const JSICKind kinds[]={JS_IC_LOAD_NAMED,JS_IC_LOAD_KEYED,JS_IC_STORE_NAMED,JS_IC_STORE_KEYED,JS_IC_LOAD_NAMED};
    CHECK(b->ic_slot_count==countof(kinds));CHECK(js_ic_feedback(b)==NULL);
    CHECK(js_ic_metadata_size(b->ic_slot_count)==2);
    const uint8_t *metadata=b->byte_code_buf+b->byte_code_len;
    CHECK(metadata[0]==0xe4&&metadata[1]==0);
    for(unsigned i=0;i<countof(kinds);i++)CHECK(js_ic_metadata_kind(metadata,i)==kinds[i]);
#ifndef _WIN32
    size_t page=(size_t)sysconf(_SC_PAGESIZE);CHECK(page>(size_t)b->byte_code_len);
    uint8_t *map=mmap(NULL,2*page,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANON,-1,0);CHECK(map!=MAP_FAILED);
    memcpy(map+page,metadata,js_ic_metadata_size(b->ic_slot_count));
    uint8_t *saved=b->byte_code_buf;b->byte_code_buf=map+page-b->byte_code_len;
    CHECK(mprotect(map,page,PROT_NONE)==0);
#endif
    JSFeedbackVector *v=js_ic_feedback_prepare(ctx->rt,b);
#ifndef _WIN32
    b->byte_code_buf=saved;if(v)v->bytecode_start=saved;
    CHECK(munmap(map,2*page)==0);
#endif
    CHECK(v&&v->slot_count==countof(kinds));
    for(unsigned i=0;i<countof(kinds);i++)CHECK(v->slots[i].kind==kinds[i]&&v->slots[i].state==JS_IC_UNINITIALIZED);
    CHECK(js_ic_feedback_prepare(ctx->rt,b)==v);JS_FreeValue(ctx,fn);
}
static size_t count_offset(JSContext *ctx,const uint8_t *wire,size_t length)
{
    BCReaderState r={.ctx=ctx,.first_atom=JS_ATOM_END,.buf_start=wire,.ptr=wire,.buf_end=wire+length,.allow_bytecode=TRUE};
    uint8_t tag,mode;uint16_t flags;uint32_t ignored;JSAtom name;
    CHECK(JS_ReadObjectAtoms(&r)==0);
    CHECK(bc_get_u8(&r,&tag)==0&&tag==BC_TAG_FUNCTION_BYTECODE);
    CHECK(bc_get_u16(&r,&flags)==0&&bc_get_u8(&r,&mode)==0&&bc_get_atom(&r,&name)==0);
    for(unsigned i=0;i<8;i++)CHECK(bc_get_leb128(&r,&ignored)==0);
    size_t offset=r.ptr-wire;JS_FreeAtom(ctx,name);bc_reader_free(&r);return offset;
}
static void serialized(JSContext *ctx)
{
    JSValue fn=compile(ctx);JSFunctionBytecode *b=code(fn);size_t size;
    uint8_t *wire=JS_WriteObject(ctx,&size,JS_MKPTR(JS_TAG_FUNCTION_BYTECODE,b),JS_WRITE_OBJ_BYTECODE);CHECK(wire&&wire[0]==BC_VERSION);
    JSValue loaded=JS_ReadObject(ctx,wire,size,JS_READ_OBJ_BYTECODE|JS_READ_OBJ_ROM_DATA);
    CHECK(!JS_IsException(loaded));JSFunctionBytecode *copy=JS_VALUE_GET_PTR(loaded);
    CHECK(copy->read_only_bytecode&&copy->ic_slot_count==b->ic_slot_count);
    CHECK(js_ic_feedback(copy)==NULL);
    CHECK(copy->byte_code_buf>=wire&&copy->byte_code_buf+copy->byte_code_len+2<=wire+size);
    size_t body=(size_t)(copy->byte_code_buf-wire),metadata=body+copy->byte_code_len;
    uint32_t pc=ic_site_pc(copy,1);CHECK(pc!=UINT32_MAX);
    size_t operand=body+pc+short_opcode_info(copy->byte_code_buf[pc]).size-4;
    JS_FreeValue(ctx,loaded);
    uint8_t saved=wire[metadata];wire[metadata]^=1;reject(ctx,wire,size);wire[metadata]=saved;
    wire[metadata+1]=0x80;reject(ctx,wire,size);wire[metadata+1]=0;
    size_t count=count_offset(ctx,wire,size);CHECK(wire[count]==5);
    wire[count]=127;reject(ctx,wire,size);wire[count]=4;reject(ctx,wire,size);
    wire[count]=6;reject(ctx,wire,size);wire[count]=5;
    uint32_t slot=get_u32(wire+operand);put_u32(wire+operand,UINT32_MAX);reject(ctx,wire,size);
    put_u32(wire+operand,0);reject(ctx,wire,size);put_u32(wire+operand,slot);
    for(size_t n=0;n<size;n++)reject(ctx,wire,n);
    loaded=JS_ReadObject(ctx,wire,size,JS_READ_OBJ_BYTECODE);CHECK(!JS_IsException(loaded));
    copy=JS_VALUE_GET_PTR(loaded);CHECK(copy->ic_slot_count==5&&js_ic_feedback(copy)==NULL);
    CHECK(js_ic_feedback_prepare(ctx->rt,copy)->slot_count==5);
    JS_FreeValue(ctx,loaded);js_free(ctx,wire);JS_FreeValue(ctx,fn);
}
static void dynamic_atom_failures(JSContext *ctx)
{
    const char *src="(function(o){let p={metadataOwnA:1,metadataOwnB:2};return p.metadataOwnA+o.metadataOwnB;})";
    JSValue fn=JS_Eval(ctx,src,strlen(src),"<ic-metadata-atoms>",JS_EVAL_TYPE_GLOBAL);
    CHECK(!JS_IsException(fn));JSFunctionBytecode *b=code(fn);CHECK(b->ic_slot_count==2);
    JSAtom a=JS_NewAtom(ctx,"metadataOwnA"),key=JS_NewAtom(ctx,"metadataOwnB");
    int ra=js_rc(ctx->rt->atom_array[a])->ref_count,rk=js_rc(ctx->rt->atom_array[key])->ref_count;
    for(unsigned corrupt_index=0;corrupt_index<2;corrupt_index++) {
        uint8_t *at=corrupt_index?b->byte_code_buf+ic_site_pc(b,1)+short_opcode_info(b->byte_code_buf[ic_site_pc(b,1)]).size-4:b->byte_code_buf+b->byte_code_len;
        uint32_t original=corrupt_index?get_u32(at):*at;
        if(corrupt_index)put_u32(at,0);else *at^=1<<2;
        size_t size;uint8_t *wire=JS_WriteObject(ctx,&size,JS_MKPTR(JS_TAG_FUNCTION_BYTECODE,b),JS_WRITE_OBJ_BYTECODE);
        if(corrupt_index)put_u32(at,original);else *at=original;
        CHECK(wire);reject(ctx,wire,size);
        JSValue result=JS_ReadObject(ctx,wire,size,JS_READ_OBJ_BYTECODE|JS_READ_OBJ_ROM_DATA);
        CHECK(JS_IsException(result));JS_FreeValue(ctx,JS_GetException(ctx));
        CHECK(js_rc(ctx->rt->atom_array[a])->ref_count==ra);
        CHECK(js_rc(ctx->rt->atom_array[key])->ref_count==rk);js_free(ctx,wire);
    }
    JS_FreeAtom(ctx,a);JS_FreeAtom(ctx,key);JS_FreeValue(ctx,fn);
}

static void *fail_metadata_alloc(void *opaque,void *ptr,size_t size)
{
    if(!size)js_free(opaque,ptr);
    return NULL;
}
static void compiler_oom(JSContext *ctx)
{
    const uint8_t source[]={0};GetLineColCache cache={.buf_start=source};
    JS_SetStripInfo(ctx->rt,JS_STRIP_DEBUG);
    JSFunctionDef *fd=js_new_function_def(ctx,NULL,FALSE,FALSE,"<metadata-oom>",source,&cache);
    JS_SetStripInfo(ctx->rt,0);CHECK(fd);
    JSParseState parser={.ctx=ctx,.cur_func=fd};
    JSAtom a=JS_NewAtom(ctx,"metadataOomA"),b=JS_NewAtom(ctx,"metadataOomB");
    emit_op(&parser,OP_undefined);emit_op(&parser,OP_get_field);emit_atom(&parser,a);emit_op(&parser,OP_drop);
    emit_op(&parser,OP_undefined);emit_op(&parser,OP_get_field);emit_atom(&parser,b);emit_op(&parser,OP_drop);emit_op(&parser,OP_return_undef);
    CHECK(resolve_variables(ctx,fd)==0&&fd->ic_slot_count==2);
    uint8_t *original=fd->byte_code.buf;size_t length=fd->byte_code.size;
    fd->ic_metadata.realloc_func=fail_metadata_alloc;fd->ic_metadata.opaque=ctx;
    CHECK(resolve_labels(ctx,fd)<0);
    CHECK(fd->byte_code.buf==original&&fd->byte_code.size==length&&!fd->use_short_opcodes);
    JS_FreeValue(ctx,JS_GetException(ctx));js_free_function_def(ctx,fd);
    CHECK(js_rc(ctx->rt->atom_array[a])->ref_count==1&&js_rc(ctx->rt->atom_array[b])->ref_count==1);
    JS_FreeAtom(ctx,a);JS_FreeAtom(ctx,b);
}

int main(void)
{
    JSRuntime *rt=JS_NewRuntime();CHECK(rt);JSContext *ctx=JS_NewContext(rt);CHECK(ctx);
    packed_and_lazy(ctx);serialized(ctx);dynamic_atom_failures(ctx);compiler_oom(ctx);JS_FreeContext(ctx);JS_FreeRuntime(rt);
    printf("IC metadata: %u checks passed\n",checks);return 0;
}
