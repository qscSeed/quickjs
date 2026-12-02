#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "quickjs.h"
extern void __llvm_profile_reset_counters(void);
int main(int argc,char **argv){
 if(argc!=2)return 2;
 int keyed=strstr(argv[1],"keyed")!=NULL,own=strstr(argv[1],"own")!=NULL;
 JSRuntime *rt=JS_NewRuntime();JSContext *ctx=JS_NewContext(rt);
 const char *src=keyed?"(function(o,k){return o[k]})":"(function(o){return o.x})";
 JSValue fn=JS_Eval(ctx,src,strlen(src),"<calibration>",JS_EVAL_TYPE_GLOBAL);
 JSValue obj=own?JS_Eval(ctx,"({0:42,x:42})",13,"<object>",JS_EVAL_TYPE_GLOBAL):JS_NewInt32(ctx,3);
 if(JS_IsException(fn)||JS_IsException(obj))abort();JSValue args[]={obj,JS_NewInt32(ctx,0)};
 for(int i=0;i<32;i++){JSValue v=JS_Call(ctx,fn,JS_UNDEFINED,keyed?2:1,args);if(JS_IsException(v))abort();JS_FreeValue(ctx,v);}
 __llvm_profile_reset_counters();
 for(int i=0;i<1000;i++){JSValue v=JS_Call(ctx,fn,JS_UNDEFINED,keyed?2:1,args);if(JS_IsException(v))abort();if(own){int32_t n;if(JS_ToInt32(ctx,&n,v)||n!=42)abort();}else if(!JS_IsUndefined(v))abort();JS_FreeValue(ctx,v);}
 JS_FreeValue(ctx,obj);JS_FreeValue(ctx,fn);JS_FreeContext(ctx);JS_FreeRuntime(rt);return 0;
}
