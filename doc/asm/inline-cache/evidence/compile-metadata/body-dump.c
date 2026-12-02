#include QJS_ENGINE_SOURCE
#include <stdio.h>
static void word(uint32_t v){if(fwrite(&v,sizeof(v),1,stdout)!=1)abort();}
static void dump(JSContext *ctx,JSFunctionBytecode *b){
 uint8_t *copy=js_malloc(ctx,b->byte_code_len);if(!copy)abort();memcpy(copy,b->byte_code_buf,b->byte_code_len);
 DynBuf atoms;js_dbuf_init(ctx,&atoms);
 for(int pc=0;pc<b->byte_code_len;){
  int op=b->byte_code_buf[pc];const JSOpCode *oi=&short_opcode_info(op);
  switch(oi->fmt){
  case OP_FMT_atom:case OP_FMT_atom_u8:case OP_FMT_atom_u16:case OP_FMT_atom_label_u8:case OP_FMT_atom_label_u16:{
   JSValue key=JS_AtomToString(ctx,get_u32(copy+pc+1));size_t size;const char *s=JS_ToCStringLen(ctx,&size,key);if(!s)abort();
   dbuf_put_u32(&atoms,size);dbuf_put(&atoms,(const uint8_t *)s,size);JS_FreeCString(ctx,s);JS_FreeValue(ctx,key);put_u32(copy+pc+1,0);break;
  }default:break;
  }
  pc+=oi->size;
 }
 if(dbuf_error(&atoms))abort();word(b->arg_count);word(b->var_count);word(b->defined_arg_count);word(b->stack_size);word(b->closure_var_count);word(b->cpool_count);word(b->byte_code_len);word(atoms.size);
 if(fwrite(atoms.buf,1,atoms.size,stdout)!=atoms.size||fwrite(copy,1,b->byte_code_len,stdout)!=(size_t)b->byte_code_len)abort();
 for(int i=0;i<b->cpool_count;i++){word(JS_VALUE_GET_TAG(b->cpool[i]));if(JS_VALUE_GET_TAG(b->cpool[i])==JS_TAG_FUNCTION_BYTECODE)dump(ctx,JS_VALUE_GET_PTR(b->cpool[i]));}
 dbuf_free(&atoms);js_free(ctx,copy);
}
int main(int argc,char **argv){
 static const char *files[]={"base.js","richards.js","deltablue.js","crypto.js","raytrace.js","earley-boyer.js","regexp.js","splay.js","navier-stokes.js","pdfjs.js","mandreel.js","gbemu-part1.js","gbemu-part2.js","code-load.js","box2d.js","zlib.js","zlib-data.js","typescript.js","typescript-input.js","typescript-compiler.js","run.js"};
 if(argc!=2)return 2;JSRuntime *rt=JS_NewRuntime();JSContext *ctx=JS_NewContext(rt);JS_SetMaxStackSize(rt,8*1024*1024);
 for(unsigned i=0;i<countof(files);i++){
  char path[4096];snprintf(path,sizeof(path),"%s/%s",argv[1],files[i]);FILE *f=fopen(path,"rb");if(!f)abort();fseek(f,0,SEEK_END);long n=ftell(f);rewind(f);char *src=js_malloc(ctx,n+1);if(fread(src,1,n,f)!=(size_t)n)abort();fclose(f);src[n]=0;
  JSValue v=JS_Eval(ctx,src,n,files[i],JS_EVAL_TYPE_GLOBAL|JS_EVAL_FLAG_COMPILE_ONLY);js_free(ctx,src);if(JS_IsException(v))abort();word(i);dump(ctx,JS_VALUE_GET_PTR(v));JS_FreeValue(ctx,v);
 }
 JS_FreeContext(ctx);JS_FreeRuntime(rt);return 0;
}
