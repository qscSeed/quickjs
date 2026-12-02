"""Key normalization and ownership boundaries for keyed IC execution.

Hashing, atom candidates, string comparison and feedback probing are separate
no-call tail continuations. Original operands remain owned on the VM stack.
Zero delegates to the existing semantic service for one ToPropertyKey conversion;
a successful result is retained before key/receiver destruction can run callbacks.
"""
from ir import I32,I64,JSValue,c

LOADS=('get_array_el','get_array_el2','get_array_el3')


def keyed(spec):return spec.name in (*LOADS,'put_array_el')


def valid(p):
    return (p.entry_abi=='keyed' and p.phase in ('hash','lookup','compare','probe') and
            keyed(p.spec) and p.spec.family in ('indexed','service_plan'))


def verify_instruction(p,b,i,fail):
    slot=1 if p.spec.name=='put_array_el' else 0
    if not valid(p):fail(b,'key normalization requires its declared keyed phase')
    if i.op=='key_hash':
        if p.phase!='hash' or i.result.type!=I64 or i.args!=(p.inputs[slot],):
            fail(b,'key hashing requires its original keyed operand')
    elif i.op=='key_lookup':
        definitions={x.result:x for block in p.blocks for x in block.instructions}
        arg=definitions.get(i.args[1]) if len(i.args)==2 else None
        if (p.phase!='lookup' or i.result.type!=I32 or len(i.args)!=2 or
            i.args[0]!=p.inputs[slot] or not arg or arg.op!='lookup_hash'):
            fail(b,'atom lookup requires its original key and incoming hash')
    elif i.op=='key_compare':
        definitions={x.result:x for block in p.blocks for x in block.instructions}
        arg=definitions.get(i.args[1]) if len(i.args)==2 else None
        if (p.phase!='compare' or i.result.type!=I64 or len(i.args)!=2 or
            i.args[0]!=p.inputs[slot] or not arg or arg.op!='lookup_candidate'):
            fail(b,'key comparison requires its original key and incoming candidate')
    elif i.op=='lookup_candidate':
        if p.phase!='compare' or i.result.type!=I32 or i.args:fail(b,'incoming candidate requires the compare ABI')
    elif i.op=='lookup_hash':
        if p.phase!='lookup' or i.result.type!=I32 or i.args:fail(b,'incoming hash requires the lookup ABI')
    elif i.op=='normalized_atom':
        if p.phase!='probe' or i.result.type!=I32 or i.args!=(p.inputs[slot],):fail(b,'normalized atom requires its original probe key')


def describe(spec,C,phase):
    from ir import Builder,OBJECT,FrameRoot
    from feedback_ir import probe
    g=Builder(spec,entry_abi='keyed');g.phase=phase
    store=spec.name=='put_array_el';receiver=g.inputs[2 if store else 1];key=g.inputs[1 if store else 0]
    if phase=='hash':
        slow=g.block('invalid_receiver');g.guard(g.tag_in(receiver,{-1}),slow)
        g.end('keyed_route',g.emit('key_hash',I64,key))
        g.at(slow).end('keyed_fail');return g.build()
    if phase=='lookup':
        g.borrow_roots.add(FrameRoot('ic_runtime').owner)
        hash_=g.emit('lookup_hash',I32)
        g.end('keyed_candidates',g.emit('key_lookup',I32,key,hash_));return g.build()
    if phase=='compare':
        g.borrow_roots.add(FrameRoot('ic_runtime').owner)
        candidate=g.emit('lookup_candidate',I32)
        g.end('keyed_compared',g.emit('key_compare',I64,key,candidate));return g.build()
    if phase!='probe':raise ValueError('unknown keyed phase')
    slow=g.block('keyed_slow');g.guard(g.tag_in(receiver,{-1}),slow)
    atom=g.emit('normalized_atom',I32,key);g.guard(g.compare('ne',atom,c(0,I32)),slow)
    obj=g.pointer(receiver,OBJECT);index=g.emit('feedback_snapshot',I32)
    if store:
        from heap_ir import replace
        from transition_ir import guarded
        probe(g,C,receiver,obj,slow,slow,
              lambda slot:replace(g,slot,g.move_operand(g.inputs[0]),receiver,keyed=True),
              store=True,atom=atom,feedback_index=index,keyed=True,
              special=lambda handler,guard:guarded(g,C,handler,atom,obj,slow))
    else:
        probe(g,C,receiver,obj,slow,slow,
              lambda slot:g.end('keyed_result',g.retain(g.load_value(slot,receiver))),
              special=lambda handler,guard:g.end('ic_special',handler,atom,obj,guard),
              atom=atom,feedback_index=index,keyed=True)
    g.at(slow)
    if store:
        from service_plans import PLANS,arguments
        g.end('service',*arguments(g,PLANS[spec.name],None))
    else:g.slow()
    return g.build()


def verify_terminal(p,b,t,fail):
    if t.op=='keyed_start':
        if not keyed(p.spec) or p.entry_abi!='stack' or t.args:fail(b,'keyed entry requires its original operands')
        return
    if not valid(p):fail(b,'keyed boundary requires its declared phase')
    if t.op=='keyed_result':
        if p.spec.family!='indexed' or p.phase!='probe' or len(t.args)!=1 or not isinstance(t.args[0],JSValue):
            fail(b,'keyed result requires its retained indexed result')
        return
    if t.op=='keyed_fail':
        if p.phase!='hash' or t.args:fail(b,'keyed failure requires the receiver guard')
        return
    definitions={i.result:i for block in p.blocks for i in block.instructions}
    arg=definitions.get(t.args[0]) if len(t.args)==1 else None
    expected={'keyed_route':('hash','key_hash',I64),'keyed_candidates':('lookup','key_lookup',I32),'keyed_compared':('compare','key_compare',I64)}.get(t.op)
    if not expected or p.phase!=expected[0] or not arg or arg.op!=expected[1] or arg.result.type!=expected[2]:
        fail(b,'keyed phase must preserve its declared scalar result')


def symbol(spec,phase='hash'):return 'qjs_bc_resume_keyed_'+phase+'_'+spec.name


def terminal(f,t):
    from native_ir import symbol as native_symbol
    if f.cached:f.store_value('%vmsp',-16,'%entry_payload','%entry_tag')
    if t.op=='keyed_start':f.terminal('keyed_entry',['b '+f.m.symbol(symbol(f.spec))]);return
    if t.op=='keyed_result':
        f.terminal('keyed_result',['b '+f.m.symbol(native_symbol('property_key_result_'+f.spec.name))],
                   [('x0',f.v(t.args[0].payload)),('x1',f.v(t.args[0].tag))]);return
    if t.op=='keyed_route':
        token=f.v(t.args[0]);flag=f.assign(f.temp(),f'icmp uge i64 {token}, 4294967296')
        prefix='key_route_'+str(len(f.exits))
        f.out(f'br i1 {flag}, label %{prefix}_lookup, label %{prefix}_probe')
        for phase in ('lookup','probe'):
            f.lines.append(prefix+'_'+phase+':')
            f.terminal('keyed_phase',['b '+f.m.symbol(symbol(f.spec,phase))],[('x2',token)])
        return
    if t.op=='keyed_fail':
        f.terminal('keyed_phase',['b '+f.m.symbol(symbol(f.spec,'probe'))],[('x2','0')]);return
    token=f.v(t.args[0]) if t.op=='keyed_compared' else f.assign(f.temp(),f'zext {f.typed(t.args[0])} to i64')
    flag=f.assign(f.temp(),f'icmp uge i64 {token}, 4294967296') if t.op=='keyed_compared' else 'false'
    zero=f.assign(f.temp(),f'icmp eq i64 {token}, 0')
    done=f.assign(f.temp(),f'or i1 {flag}, {zero}')
    prefix='key_compare_route_'+str(len(f.exits))
    f.out(f'br i1 {done}, label %{prefix}_probe, label %{prefix}_compare')
    for phase in ('compare','probe'):
        f.lines.append(prefix+'_'+phase+':')
        f.terminal('keyed_phase',['b '+f.m.symbol(symbol(f.spec,phase))],[('x2',token)])


def programs(op,C):
    from native_ir import N,P,define
    if op.name in LOADS:
        role=lambda s:'property_key_'+s+'_'+op.name
        define(role('result'),op.name,(I64,I64),'retained result; release the original key before receiver completion')
        define(role('released'),op.name,(),'result protected across destruction of the consumed key')
        p=N(role('result'),C);pair=(p.param(0),p.param(1))
        if op.name=='get_array_el3':
            p.jump_native('property_result_'+op.name,*pair)
        else:
            key=p.value(p.reg('sp'),-16);dead=p.dec(key)
            destroy,ready=p.block('destroy_key'),p.block('key_released');p.branch(dead,destroy,ready)
            p.at(destroy);p.put(p.reg('state'),C['JS_ASM_SCRATCH']+16,pair);p.service('destroy',key,role('released'))
            p.at(ready);p.jump_native('property_result_'+op.name,*pair)
        out=[p.build()]
        p=N(role('released'),C);p.jump_native('property_result_'+op.name,*p.value(p.reg('state'),C['JS_ASM_SCRATCH']+16));out.append(p.build())
        return out
    if op.name!='put_array_el':return []
    role=lambda s:'property_key_store_'+s
    for phase,args in [('old',(I64,I64)),('key',()),('receiver',()),('done',())]:
        define(role(phase),op.name,args,'value published; release replaced owner, key and receiver once, in order')
    out=[]
    for phase,offset in [('old',None),('key',-32),('receiver',-48)]:
        p=N(role(phase),C);value=(p.param(0),p.param(1)) if offset is None else p.value(p.reg('sp'),offset)
        next_=role({'old':'key','key':'receiver','receiver':'done'}[phase])
        dead=p.dec(value);destroy,ready=p.block('destroy_'+phase),p.block(phase+'_released');p.branch(dead,destroy,ready)
        p.at(destroy);p.service('destroy',value,next_)
        p.at(ready);p.jump_native(next_);out.append(p.build())
    p=N(role('done'),C);p.dispatch(p.address(p.reg('sp'),-48));out.append(p.build())
    return out
