/* Known allocation, dependency, invalidation, owner-copy and free counts. */
#include "../quickjs.c"
int main(int argc,char **argv)
{
    assert(argc==7);
    unsigned purpose=atoi(argv[1]),depth=atoi(argv[2]),watch=atoi(argv[3]);
    unsigned owners=atoi(argv[4]),invalidate=atoi(argv[5]),release=atoi(argv[6]);
    assert(purpose<2&&depth<=3&&watch<=1&&(owners==1||owners==6)&&invalidate<=1&&release<=2);
    JSRuntime *rt=JS_NewRuntime();assert(rt);JSContext *ctx=JS_NewContext(rt);assert(ctx);
    JSValue proto=JS_NULL;
    for(unsigned i=0;i<depth;i++){
        JSValue next=JS_NewObjectProto(ctx,proto);assert(!JS_IsException(next));JS_FreeValue(ctx,proto);proto=next;
    }
    JSValue root=JS_NewObjectProto(ctx,proto);JS_FreeValue(ctx,proto);assert(!JS_IsException(root));
    const char *source=purpose?"(function(o){o.x=1;})":"(function(o){return o.x;})";
    JSValue fn=JS_Eval(ctx,source,strlen(source),"<cell-calibration>",JS_EVAL_TYPE_GLOBAL);assert(!JS_IsException(fn));
    JSFunctionBytecode *b=JS_VALUE_GET_OBJ(fn)->u.func.function_bytecode;
    JSFeedbackVector *feedback=js_ic_feedback_prepare(rt,b);assert(feedback&&feedback->slot_count==1);
    for(unsigned i=0;i<4;i++)assert(ic_diag_groups[i].allocated==0);
    qjs_ic_work_checkpoint();
    JSObject *object=JS_VALUE_GET_OBJ(root);
    JSICValidityCell *cell=js_ic_cell_new(rt,object,object,depth,watch,purpose);assert(cell);
    JSICHandler handler={.shape_id=object->shape->ic_shape_id,.key=JS_NewAtom(ctx,"x"),
                         .class_id=JS_CLASS_OBJECT,.kind=purpose?JS_IC_STORE_TRANSITION:JS_IC_LOAD_PROTO_FIELD,
                         .validity=cell};assert(handler.shape_id&&handler.key);
    for(unsigned i=0;i<owners;i++){handler.shape_id=object->shape->ic_shape_id+i;js_ic_feedback_record(rt,feedback->slots,&handler);}
    JS_FreeAtom(ctx,handler.key);js_ic_cell_release(rt,cell,IC_DIAG_RECORD_LOCAL);
    if(invalidate){
        JSShape *shape=watch||!depth?object->shape:object->shape->proto->shape;
        js_ic_invalidate_shape(shape,"calibration",1);
    }
    if(release){JS_FreeValue(ctx,fn);fn=JS_UNDEFINED;}
    if(release==2)js_ic_mega_free(rt);
    qjs_ic_work_dump();
    JS_FreeValue(ctx,fn);JS_FreeValue(ctx,root);JS_FreeContext(ctx);JS_FreeRuntime(rt);
    return 0;
}
