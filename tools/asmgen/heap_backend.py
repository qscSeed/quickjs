"""Generate heap replacement/refcount CFGs, with C only on destruction."""
from ir import I32,c


def instruction(f,i,lhs):
    if i.op=='typed_store':
        pointer,_,_,scalar=i.args
        width={'i8':1,'i16':2,'i32':4,'float':4,'double':8}[scalar.type.value]
        f.out(f'store {f.typed(scalar)}, ptr {f.v(pointer)}, align {width}')
        f.assign(lhs,'or i1 true, false')
    elif i.op=='heap_replace':
        slot,value,receiver=i.args
        if i.attrs.get('initialize'):payload,tag='0','3'
        else:
            payload=f.assign(f.temp(),f'load i64, ptr {f.v(slot)}, align 8')
            pointer=f.gep(f.v(slot),8);tag=f.assign(f.temp(),f'load i64, ptr {pointer}, align 8')
        f.store_value(f.v(slot),0,*f.pack(value))
        first=f.assign(f.temp(),f'insertvalue {{i64,i64}} poison, i64 {payload}, 0')
        f.assign(lhs,f'insertvalue {{i64,i64}} {first}, i64 {tag}, 1')
    elif i.op=='array_count_store':
        ptr=f.gep(f.v(i.args[0]),f.m.c['JS_ASM_ARRAY_COUNT'])
        f.out(f'store {f.typed(i.args[1])}, ptr {ptr}, align 4');f.assign(lhs,'or i1 true, false')
    else:
        f.store_value(f.v(i.args[0]),0,*f.pack(i.args[1]));f.assign(lhs,'or i1 true, false')


def complete(f,value):
    region=f.temp()[1:]
    payload,tag=f.pack(value)
    ref=f.assign(f.temp(),f'icmp slt i64 {tag}, 0')
    f.out(f'br i1 {ref}, label %{region}_release_heap_owner, label %{region}_heap_owner_released')
    f.lines.append(region+'_release_heap_owner:')
    ptr=f.assign(f.temp(),f'inttoptr i64 {payload} to ptr');counter=f.gep(ptr,f.m.c['JS_ASM_REFCOUNT'])
    count=f.assign(f.temp(),f'load i32, ptr {counter}, align 1');count=f.assign(f.temp(),f'sub i32 {count}, 1')
    f.out(f'store i32 {count}, ptr {counter}, align 1');dead=f.assign(f.temp(),f'icmp sle i32 {count}, 0')
    f.out(f'br i1 {dead}, label %{region}_destroy_heap_owner, label %{region}_heap_owner_released')
    f.lines.append(region+'_destroy_heap_owner:')
    if f.cached:f.store_value('%vmsp',-16,'%entry_payload','%entry_tag')
    f.terminal('destroy',['b '+f.m.symbol('qjs_bc_heap_destroy_'+f.spec.name)],[('x4',payload),('x5',tag)])
    f.lines.append(region+'_heap_owner_released:')
    from service_completion import complete as finish
    finish(f,c(0,I32))
