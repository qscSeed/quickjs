#include "quickjs.h"
#include "quickjs-libc.h"
#include <stdio.h>
#include <stdlib.h>
extern void qjs_slot_checkpoint(void);
extern void qjs_slot_dump(void);
int main(int argc,char **argv){
 if(argc!=2)return 2;
 FILE *f=fopen(argv[1],"rb");if(!f)return 2;
 if(fseek(f,0,SEEK_END))return 2;long n=ftell(f);if(n<0||fseek(f,0,SEEK_SET))return 2;
 char *s=malloc(n+1);if(!s||fread(s,1,n,f)!=(size_t)n)return 2;s[n]=0;fclose(f);
 JSRuntime *rt=JS_NewRuntime();JSContext *ctx=JS_NewContext(rt);qjs_slot_checkpoint();
 JSValue v=JS_Eval(ctx,s,n,argv[1],JS_EVAL_TYPE_GLOBAL);int err=JS_IsException(v);
 if(err)js_std_dump_error(ctx);JS_FreeValue(ctx,v);qjs_slot_dump();JS_FreeContext(ctx);JS_FreeRuntime(rt);free(s);return err;
}
