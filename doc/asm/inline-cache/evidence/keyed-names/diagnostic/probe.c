#define CONFIG_IC_TEST 1
#include "quickjs.c"
static JSValue zero(JSContext *ctx,JSValueConst self,int argc,JSValueConst *argv){return JS_NewInt32(ctx,0);}
static JSValue output(JSContext *ctx,JSValueConst self,int argc,JSValueConst *argv)
{
    const char *text=JS_ToCString(ctx,argv[0]);printf("%s",text);JS_FreeCString(ctx,text);
    JSValue global=JS_GetGlobalObject(ctx);
    for(unsigned i=0;i<2;i++) {
        const char *name=i?"dynamic":"literal";JSValue fn=JS_GetPropertyStr(ctx,global,name);
        JSFunctionBytecode *b=JS_VALUE_GET_OBJ(fn)->u.func.function_bytecode;
        printf(" %s:",name);
        if(!b->feedback)printf("cold");
        else for(uint32_t j=0;j<b->feedback->slot_count;j++) {
            JSICFeedbackSlot *slot=&b->feedback->slots[j];
            if(slot->kind==JS_IC_LOAD_KEYED)printf("state=%u,count=%u,poly=%u",slot->state,slot->count,slot->polymorphic!=NULL);
        }
        JS_FreeValue(ctx,fn);
    }
    JS_FreeValue(ctx,global);putchar('\n');return JS_UNDEFINED;
}
int main(int argc,char **argv)
{
    FILE *f=fopen(argv[1],"rb");if(!f)return 1;fseek(f,0,SEEK_END);long len=ftell(f);rewind(f);static char source[8192];if(len<0||len>=(long)sizeof(source))return 1;fread(source,1,len,f);source[len]=0;fclose(f);
    JSRuntime *rt=JS_NewRuntime();JSContext *ctx=JS_NewContext(rt);JSValue global=JS_GetGlobalObject(ctx),perf=JS_NewObject(ctx);
    JS_SetPropertyStr(ctx,perf,"now",JS_NewCFunction(ctx,zero,"now",0));JS_SetPropertyStr(ctx,global,"performance",perf);
    JS_SetPropertyStr(ctx,global,"print",JS_NewCFunction(ctx,output,"print",1));JS_FreeValue(ctx,global);
    JSValue v=JS_Eval(ctx,source,len,"<feedback-state-diagnostic>",JS_EVAL_TYPE_GLOBAL);
    if(JS_IsException(v)){JSValue e=JS_GetException(ctx);const char *s=JS_ToCString(ctx,e);fprintf(stderr,"%s\n",s?s:"exception");return 1;}
    JS_FreeValue(ctx,v);JS_FreeContext(ctx);JS_FreeRuntime(rt);return 0;
}
