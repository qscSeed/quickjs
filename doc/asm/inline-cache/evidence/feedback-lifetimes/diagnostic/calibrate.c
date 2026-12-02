#include "diagnostic-main.c"
int main(int argc,char **argv)
{
    assert(argc==4);const char *kind=argv[1];int n=atoi(argv[2]),release=atoi(argv[3]);
    const char *src=!strcmp(kind,"named")||!strcmp(kind,"disabled")?"(function(o){return o.x})":!strcmp(kind,"two")?"(function(o){return o.x+o.y})":!strcmp(kind,"keyed")?"(function(o,k){return o[k]})":!strcmp(kind,"store")?"(function(o,v){o.x=v})":"(function(o,k,v){o[k]=v})";
    JSRuntime *rt=JS_NewRuntime();JSContext *ctx=JS_NewContext(rt);
    JSValue fn=JS_Eval(ctx,src,strlen(src),"<vector-calibration>",JS_EVAL_TYPE_GLOBAL);assert(!JS_IsException(fn));
    JSValue obj=JS_NewObject(ctx);assert(JS_SetPropertyStr(ctx,obj,"x",JS_NewInt32(ctx,17))==1);assert(JS_SetPropertyStr(ctx,obj,"y",JS_NewInt32(ctx,17))==1);
    JSValue key=JS_NewString(ctx,"x");JSValue args[]={obj,key,JS_NewInt32(ctx,17)};int count=3;
    if(!strcmp(kind,"store")){args[1]=JS_NewInt32(ctx,17);count=2;}else if(!strcmp(kind,"keyed"))count=2;else if(!strcmp(kind,"named")||!strcmp(kind,"two")||!strcmp(kind,"disabled"))count=1;
    JSFunctionBytecode *b=JS_VALUE_GET_OBJ(fn)->u.func.function_bytecode;
    if(!strcmp(kind,"disabled"))js_ic_feedback_set(b,&js_ic_disabled_feedback);
    qjs_ic_work_checkpoint();
    for(int i=0;i<n;i++) {
        JSValue v=JS_Call(ctx,fn,JS_UNDEFINED,count,args);assert(!JS_IsException(v));
        if(strstr(kind,"store"))assert(JS_IsUndefined(v));else {int32_t x;assert(JS_ToInt32(ctx,&x,v)==0&&x==(!strcmp(kind,"two")?34:17));}
        JS_FreeValue(ctx,v);
    }
    if(strcmp(kind,"disabled")) {
        assert(ic_vector_groups[1].allocated==(n!=0));
        if(n){JSFeedbackVector *v=js_ic_feedback(b);assert(v&&v->slots[0].reserved==(uint64_t)(!strcmp(kind,"two")?2*n-1:n-1));}
    }else assert(ic_vector_groups[1].allocated==0);
    if(release){JS_FreeValue(ctx,fn);fn=JS_UNDEFINED;assert(ic_vector_groups[1].freed==(n>0&&strcmp(kind,"disabled")));}
    qjs_ic_work_dump();JS_FreeValue(ctx,fn);JS_FreeValue(ctx,key);JS_FreeValue(ctx,obj);JS_FreeContext(ctx);JS_FreeRuntime(rt);return 0;
}
