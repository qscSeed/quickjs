"""Direct bytecode-site feedback and structurally guarded property slots.

All cache hits are ordinary IR loads and owner operations. Only cold recording
crosses a C bridge; unsupported/disabled feedback reuses the original IR lookup.
"""
from ir import (I1,I8,I16,I32,I64,OBJECT,SLOT,FEEDBACK,FEEDBACK_SLOT,
                IC_HANDLER,MEGA_CACHE,FrameRoot,c)


def field_entry(spec,C):
    from ir import Builder,BYTES
    g=Builder(spec);receiver=g.inputs[0];atom=g.emit('atom',I32)
    feedback_index=g.emit('feedback_index',I32)
    object_=g.block('ic_object');primitive=g.block('ic_primitive')
    fallback,miss=g.block('ic_original_lookup'),g.block('ic_record_miss')
    g.branch(g.tag_in(receiver,{-1}),object_,primitive)
    g.at(object_);obj=g.pointer(receiver,OBJECT)
    probe(g,C,receiver,obj,fallback,miss,
          lambda slot:g.finish(g.retain(g.load_value(slot,receiver))),
          special=lambda handler:g.end('ic_special',handler,atom,obj),atom=atom,feedback_index=feedback_index)
    g.at(primitive)
    if spec.length:
        string=g.block('ic_string_length')
        g.branch(g.tag_in(receiver,{-7,-6}),string,fallback)
        g.at(string)
        length=g.load_field('string.length',g.pointer(receiver,BYTES))
        g.finish(g.binary('and',length,c(0x7fffffff,I32)))
    else:g.jump(fallback)
    g.at(fallback).end('field_extended',atom)
    g.at(miss).end('ic_miss',atom)
    return g.build()


def probe(g,C,receiver,obj,fallback,miss,on_hit,store=False,special=None,atom=None,feedback_index=None,keyed=False):
    shape_id=g.load_field('shape.identity',g.load_field('object.shape',obj))
    g.guard(g.compare('ne',shape_id,c(0)),fallback)
    g.borrow_roots.add(FrameRoot('feedback').owner)
    feedback=g.emit('frame_feedback',FEEDBACK)
    g.guard(g.compare('ne',feedback,c(0,FEEDBACK)),miss)
    count=g.load_field('feedback.count',feedback)
    g.guard(g.compare('ult',feedback_index,count),fallback)
    slot=g.address(feedback,g.cast('zext',feedback_index,I64),
                   C['JS_ASM_IC_SLOT_SIZE'],C['JS_ASM_FEEDBACK_SLOTS'],FEEDBACK_SLOT)
    primary=g.address(slot,c(0),offset=C['JS_ASM_IC_PRIMARY'],kind=IC_HANDLER)
    secondary=g.block('ic_secondary')
    wanted=C['JS_ASM_IC_STORE_FIELD' if store else 'JS_ASM_IC_LOAD_FIELD']

    def attempt(handler,next_,shared=False):
        g.guard(g.compare('eq',shape_id,g.load_field('handler.shape',handler)),next_)
        if shared or keyed:g.guard(g.compare('eq',g.load_field('handler.key',handler),atom),next_)
        cls=g.load_field('object.class',obj)
        tag=g.binary('or',g.cast('zext',cls,I32),c(wanted<<16,I32))
        fast,other=g.block('ic_direct_slot'),g.block('ic_other_handler')
        g.branch(g.compare('eq',g.load_field('handler.guard',handler),tag),fast,other)
        g.at(other)
        g.guard(g.compare('eq',cls,g.load_field('handler.class',handler)),next_)
        if special:special(handler)
        else:g.jump(fallback)
        g.at(fast)
        checked=g.emit('ic_property_slot',SLOT,obj,handler,receiver,store=store)
        on_hit(checked)

    attempt(primary,secondary)
    g.at(secondary)
    state=g.load_field('ic.state',slot)
    poly,other=g.block('ic_polymorphic'),g.block('ic_other_state')
    g.branch(g.compare('eq',state,c(C['JS_ASM_IC_POLYMORPHIC'],I8)),poly,other)
    g.at(other)
    shared=g.block('ic_shared_megamorphic')
    g.guard(g.compare('ne',state,c(C['JS_ASM_IC_GENERIC'],I8)),fallback)
    g.branch(g.compare('eq',state,c(C['JS_ASM_IC_MEGAMORPHIC'],I8)),shared,miss)
    g.at(shared)
    g.borrow_roots.add(FrameRoot('ic_runtime').owner)
    cache=g.emit('runtime_megacache',MEGA_CACHE)
    g.guard(g.compare('ne',cache,c(0,MEGA_CACHE)),fallback)
    cls=g.cast('zext',g.load_field('object.class',obj),I32)
    hash_=g.binary('xor',g.cast('trunc',shape_id,I32),
                    g.cast('trunc',g.binary('lshr',shape_id,c(32)),I32))
    hash_=g.binary('xor',hash_,g.binary('xor',atom,g.binary('shl',cls,c(C['JS_ASM_MEGA_CLASS_SHIFT'],I32))))
    index=g.cast('zext',g.binary('and',hash_,c((1<<C['JS_ASM_MEGA_PRIMARY_BITS'])-1,I32)),I64)
    mode='STORE' if store else 'LOAD'
    handler=g.address(cache,index,C['JS_ASM_IC_HANDLER_SIZE'],C['JS_ASM_MEGA_'+mode+'_PRIMARY'],IC_HANDLER)
    victim=g.block('ic_shared_victim')
    attempt(handler,victim,True)
    g.at(victim)
    hash_=g.binary('xor',g.binary('xor',g.binary('lshr',hash_,c(C['JS_ASM_MEGA_PRIMARY_BITS'],I32)),hash_),
                    g.binary('shl',atom,c(C['JS_ASM_MEGA_KEY_SHIFT'],I32)))
    index=g.cast('zext',g.binary('and',hash_,c((1<<C['JS_ASM_MEGA_SECONDARY_BITS'])-1,I32)),I64)
    handler=g.address(cache,index,C['JS_ASM_IC_HANDLER_SIZE'],C['JS_ASM_MEGA_'+mode+'_SECONDARY'],IC_HANDLER)
    attempt(handler,miss,True)
    g.at(poly)
    table=g.load_field('ic.polymorphic',slot)
    count=g.cast('zext',g.load_field('ic.count',slot),I64)
    predecessor=g.current
    loop,candidate,advance=[g.block(n) for n in ('ic_poly_loop','ic_poly_candidate','ic_poly_next')]
    g.jump(loop);g.at(loop)
    index=g.merge(I64,[(c(1),predecessor)]) # primary already checked entry zero
    g.branch(g.compare('ult',index,count),candidate,miss)
    g.at(candidate)
    handler=g.address(table,index,C['JS_ASM_IC_HANDLER_SIZE'],kind=IC_HANDLER)
    attempt(handler,advance)
    g.at(advance)
    next_=g.binary('add',index,c(1));g.jump(loop);g.add_incoming(index,next_,advance)


def verify_instruction(program,b,i,fail,definitions,dom):
    if program.entry_abi not in ('stack','keyed') or not (program.spec.family in ('field','indexed') or
            program.spec.family=='service_plan' and program.spec.name in ('put_field','put_array_el')):
        fail(b,'feedback is restricted to property-handler entries')
    if i.op in ('frame_feedback','feedback_index','feedback_snapshot','runtime_megacache'):
        if i.args or i.result.type!=({'frame_feedback':FEEDBACK,'feedback_index':I32,'feedback_snapshot':I32,'runtime_megacache':MEGA_CACHE}[i.op]):
            fail(b,'invalid feedback frame/PC snapshot')
        if i.op=='feedback_snapshot':
            from keyed_ir import keyed
            if not keyed(program.spec) or program.entry_abi!='keyed' or program.phase!='probe':fail(b,'feedback snapshot requires its consumed keyed operand')
        if i.op=='feedback_index':
            if sum(x.op=='feedback_index' for block in program.blocks for x in block.instructions)!=1:
                fail(b,'feedback index must be decoded exactly once')
        if i.op=='feedback_index' and program.spec.name in ('get_field','get_field2','put_field'):
            position=next(n for n,x in enumerate(b.instructions) if x is i)
            if not any(d.op in ('atom','decode') and block in dom[b] and
                       (block is not b or n<position)
                       for block in program.blocks for n,d in enumerate(block.instructions)):
                fail(b,'feedback index must follow its completed operand decode')
        return
    if len(i.args)!=3 or i.result.type!=SLOT or i.args[0].type!=OBJECT or i.args[1].type!=IC_HANDLER:
        fail(b,'cached property slot requires its receiver and handler')
    obj,handler,receiver=i.args
    store=program.spec.name in ('put_field','put_array_el')
    receiver_slot=2 if program.spec.name=='put_array_el' else 1 if store or program.spec.family=='indexed' else 0
    if i.attrs.get('store')!=store or receiver!=program.inputs[receiver_slot]:
        fail(b,'cached property slot must preserve its original receiver')
    verify_handler_guards(program,b,obj,handler,receiver,fail,definitions,
                          C_kind='JS_ASM_IC_STORE_FIELD' if store else 'JS_ASM_IC_LOAD_FIELD')


def verify_special(program,b,t,fail,definitions):
    # Reuse the decoded-atom proof without granting special descriptor access.
    if len(t.args)!=3 or t.args[0].type!=IC_HANDLER or t.args[2].type!=OBJECT:
        fail(b,'special IC continuation requires its guarded handler and receiver')
    atom=t.args[1]
    indexed=program.spec.family=='indexed'
    if (program.entry_abi not in ('stack','keyed') or program.spec.family not in ('field','indexed') or atom.type!=I32 or
            atom.constant or definitions[atom.id][2].op!=('normalized_atom' if indexed else 'atom')):
        fail(b,'special IC continuation requires its original decoded atom')
    verify_handler_guards(program,b,t.args[2],t.args[0],program.inputs[1 if indexed else 0],fail,definitions)


def verify_handler_guards(program,b,obj,handler,receiver,fail,definitions,C_kind=None):
    def definition(v):return None if v.constant else definitions[v.id][2]
    from generate import C
    def metadata(v):
        d=definition(v)
        if not d:return None
        if d.op=='frame_feedback':return ('vector',v)
        if d.op=='address':
            base=definition(d.args[0])
            if base and base.op=='runtime_megacache':
                mode='STORE' if program.spec.name in ('put_field','put_array_el') else 'LOAD'
                offset=d.attrs['offset']
                table=next((t for t in ('PRIMARY','SECONDARY') if offset==C['JS_ASM_MEGA_'+mode+'_'+t]),None)
                index=definition(d.args[1])
                masked=definition(index.args[0]) if index and index.op=='zext' else None
                if (not table or d.attrs['scale']!=C['JS_ASM_IC_HANDLER_SIZE'] or not masked or
                    masked.op!='and' or masked.args[1]!=c((1<<C['JS_ASM_MEGA_'+table+'_BITS'])-1,I32)):
                    fail(b,'shared handler requires bounded index and correct load/store namespace')
                return ('shared',d.args[0])
            origin=metadata(d.args[0])
            if origin and origin[0]=='vector':
                index=definition(d.args[1])
                decoded=definition(index.args[0]) if index and index.op=='zext' else None
                if (d.attrs['scale']!=C['JS_ASM_IC_SLOT_SIZE'] or d.attrs['offset']!=C['JS_ASM_FEEDBACK_SLOTS'] or
                    not decoded or decoded.op not in ('feedback_index','feedback_snapshot')):
                    fail(b,'site handler requires its decoded slot index and vector stride')
                return ('site',origin[1],decoded.result)
            return origin if origin and origin[0]=='site' else None
        if d.op=='field' and d.attrs['field']=='ic.polymorphic':return metadata(d.args[0])
        return None
    origin=metadata(handler)
    if not origin:fail(b,'cache handler must originate in its feedback vector or shared table')
    pointer=definition(obj)
    if not pointer or pointer.op!='operand_pointer' or pointer.args!=(receiver,):
        fail(b,'cached property slot is not receiver-rooted')
    def field(v,name,base=None):
        d=definition(v)
        return bool(d and d.op=='field' and d.attrs['field']==name and (base is None or d.args==(base,)))
    def true_dominates(block):
        pending=[program.entry];seen=set()
        while pending:
            current=pending.pop()
            if current in seen:continue
            if current is b:return False
            seen.add(current);t=current.terminator
            successors=t.args[1:] if t.op=='branch' else t.args if t.op=='jump' else ()
            pending.extend(target for n,target in enumerate(successors) if current is not block or n!=0)
        return True
    shape=False;class_=False;kind=False;nonzero=False;key=False;cache_live=False;vector_live=False;bounded=False
    from keyed_ir import keyed
    dynamic=keyed(program.spec);normalized=False;dynamic_key=False
    key_operand=program.inputs[1 if program.spec.name=='put_array_el' else 0] if dynamic else None
    def key_atom(v):
        d=definition(v)
        return bool(d and d.op=='normalized_atom' and d.args==(key_operand,))
    from generate import C
    expected=C[C_kind] if C_kind else None
    for block in program.blocks:
        t=block.terminator
        if t.op!='branch' or not true_dominates(block):continue
        compare=definition(t.args[0])
        if not compare or compare.op!='compare':continue
        left,right=compare.args
        if (origin[0]=='site' and compare.attrs['predicate']=='ult' and
            left==origin[2] and field(right,'feedback.count',origin[1])):bounded=True
        for a,z in [(left,right),(right,left)]:
            predicate=compare.attrs['predicate']
            if dynamic:
                if predicate=='ne' and key_atom(a) and z==c(0,I32):normalized=True
                if predicate=='eq' and field(a,'handler.key',handler) and key_atom(z):dynamic_key=True
            if origin[0]=='site':
                if predicate=='ne' and a==origin[1] and z==c(0,FEEDBACK):vector_live=True
            if origin[0]=='shared':
                if predicate=='ne' and a==origin[1] and z==c(0,MEGA_CACHE):cache_live=True
                atom=definition(z)
                if predicate=='eq' and field(a,'handler.key',handler) and atom and atom.op in ('atom','decode','normalized_atom'):key=True
            if predicate=='eq' and field(a,'handler.shape',handler) and field(z,'shape.identity'):
                shape_field=definition(z);base=definition(shape_field.args[0])
                if base and base.op=='field' and base.attrs['field']=='object.shape' and base.args==(obj,):shape=True
            if predicate=='eq' and field(a,'handler.class',handler) and field(z,'object.class',obj):class_=True
            if predicate=='eq' and expected is not None and field(a,'handler.kind',handler) and z==c(expected,I8):kind=True
            if predicate=='eq' and expected is not None and field(a,'handler.guard',handler):
                tag=definition(z)
                if tag and tag.op=='or' and tag.args[1]==c(expected<<16,I32):
                    extended=definition(tag.args[0])
                    if extended and extended.op=='zext' and field(extended.args[0],'object.class',obj):
                        class_=True;kind=True
            if predicate=='ne' and field(a,'shape.identity') and z==c(0):
                base=definition(definition(a).args[0])
                if base and base.op=='field' and base.attrs['field']=='object.shape' and base.args==(obj,):nonzero=True
    if not (shape and class_ and (kind or expected is None) and nonzero):
        fail(b,'cached slot requires nonzero layout, shape, class and handler-kind guards')
    if origin[0]=='site' and not(vector_live and bounded):
        fail(b,'site cache requires live vector and bounded slot index')
    if dynamic and not(normalized and dynamic_key):
        fail(b,'keyed cache requires its normalized nonzero operand and exact handler key')
    if origin[0]=='shared' and not(key and cache_live):
        fail(b,'shared cache requires key and cache-liveness guards')


def terminal(f,t):
    if t.op=='ic_special':
        handler=f.assign(f.temp(),f'ptrtoint {f.typed(t.args[0])} to i64')
        atom=f.assign(f.temp(),f'zext {f.typed(t.args[1])} to i64')
        if f.cached:f.store_value('%vmsp',-16,'%entry_payload','%entry_tag')
        f.terminal('IC_continuation',['b '+f.m.symbol('qjs_bc_resume_native_property_ic_'+f.spec.name)],
                   [('x0',handler),('x1',atom)])
        return
    atom=f.assign(f.temp(),f'zext {f.typed(t.args[0])} to i64')
    if f.cached:f.store_value('%vmsp',-16,'%entry_payload','%entry_tag')
    f.terminal('ic_miss',['b '+f.m.symbol('qjs_bc_ic_miss_'+('cached_' if f.cached else 'plain_')+f.spec.name)],
               [('x1',atom),('x2',str(f.spec.pc_advance+1))])


def bridges(ops,export,sym,cached):
    from frames import publish_state
    from field_backend import symbol
    out=[]
    for op in ops:
        if op.family!='field':continue
        for inbound in ([False,True] if cached else [False]):
            out += [export('qjs_bc_ic_miss_'+('cached_' if inbound else 'plain_')+op.name),
                    publish_state(),'    CALL_C js_asm_ic_named_miss\n    mov x2, x0\n']
            if inbound:out.append('    ldp x0, x1, [x21, #-16]\n')
            out.append('    b '+sym(symbol(op,inbound))+'\n')
    return ''.join(out)


def programs(op,C):
    """Non-own handlers, with no C between validation and live-slot read."""
    from native_ir import N,P,define
    indexed=op.family=='indexed';receiver_offset=-32 if indexed else -16
    result_role=('property_key_result_' if indexed else 'property_result_')+op.name
    role='property_ic_'+op.name
    define(role,op.name,(P,I32),
           'borrow guarded feedback/receiver until retaining current result or getter; weak holder requires a live validity cell')
    p=N(role,C);handler,atom=p.param(0),p.param(1)
    kind=p.load(handler,C['JS_ASM_IC_KIND'],I8)
    fallback,miss=p.block('original_lookup'),p.block('invalidated_record')

    def descriptor_slot(holder):
        values=p.load(holder,C['JS_ASM_OBJECT_PROP'],P)
        index=p.cast('zext',p.load(handler,C['JS_ASM_IC_INDEX'],I32),I64)
        return p.address(values,index=index,scale=16)

    def data_result(slot):
        value=p.value(slot)
        p.retain(value);p.jump_native(result_role,*value)

    # A prototype-data handler has a known descriptor kind and always needs
    # a live ancestor cell. Keep its completion independent of missing/getter/
    # intrinsic dispatch. get_length retains its intrinsic-oriented path.
    split_data=not op.length
    if split_data:
        data,other=p.block('prototype_data'),p.block('other_handler_kind')
        p.branch(p.compare('eq',kind,c(C['JS_ASM_IC_LOAD_PROTO_FIELD'],I8)),data,other)
        p.at(data)
        cell=p.load(handler,C['JS_ASM_IC_VALIDITY'],P)
        p.guard(p.compare('ne',cell,c(0,P)),miss)
        p.guard(p.compare('eq',p.load(cell,C['JS_ASM_IC_CELL_VALID'],I32),c(1,I32)),miss)
        value=p.block('prototype_data_value');p.jump(value);p.at(value)
        data_result(descriptor_slot(p.emit('native_ic_holder',P,cell)))
        p.at(other)
    first=C['JS_ASM_IC_LOAD_GETTER'] if split_data else C['JS_ASM_IC_LOAD_PROTO_FIELD']
    supported=p.binary('and',p.compare('uge',kind,c(first,I8)),
                       p.compare('ule',kind,c(C['JS_ASM_IC_TYPED_ARRAY_LENGTH'],I8)))
    pending=p.block('pending_initialization')
    p.guard(supported,pending)
    cell=p.load(handler,C['JS_ASM_IC_VALIDITY'],P)
    weak,own,dispatch=[p.block(n) for n in ('weak_cell','own_descriptor','special_kind')]
    p.branch(p.compare('ne',cell,c(0,P)),weak,own)
    p.at(weak)
    p.guard(p.compare('eq',p.load(cell,C['JS_ASM_IC_CELL_VALID'],I32),c(1,I32)),miss)
    weak_holder=p.emit('native_ic_holder',P,cell)
    weak_predecessor=p.current;p.jump(dispatch)
    p.at(own)
    permitted=p.binary('or',p.compare('eq',kind,c(C['JS_ASM_IC_LOAD_GETTER'],I8)),
                       p.compare('eq',kind,c(C['JS_ASM_IC_LOAD_MISSING'],I8)))
    p.guard(permitted,miss)
    root=p.cast('inttoptr',p.load(p.reg('sp'),receiver_offset),P)
    own_predecessor=p.current;p.jump(dispatch)
    p.at(dispatch);holder=p.merge(P,[(weak_holder,weak_predecessor),(root,own_predecessor)])
    missing,not_missing=p.block('missing'),p.block('present')
    p.branch(p.compare('eq',kind,c(C['JS_ASM_IC_LOAD_MISSING'],I8)),missing,not_missing)
    p.at(missing);p.jump_native(result_role,c(0),c(3))
    p.at(not_missing)
    intrinsic,descriptor=p.block('typed_length'),p.block('live_descriptor')
    p.branch(p.compare('eq',kind,c(C['JS_ASM_IC_TYPED_ARRAY_LENGTH'],I8)),intrinsic,descriptor)
    p.at(intrinsic)
    # Exactly JS_NewInt32(view->u.array.count), including detached/RAB zeroes.
    receiver=p.cast('inttoptr',p.load(p.reg('sp'),receiver_offset),P)
    length=p.cast('sext',p.load(receiver,C['JS_ASM_ARRAY_COUNT'],I32),I64)
    p.jump_native(result_role,length,c(0))
    p.at(descriptor)
    if split_data:
        # Remaining supported kinds are getter/missing/intrinsic; the latter
        # two have already completed, so this is exactly the getter case.
        p.jump_native('property_accessor_'+op.name,
                      c(C['JS_ASM_PROP_GETSET']<<C['JS_ASM_SHAPE_PROP_FLAGS_SHIFT'],I32),descriptor_slot(holder))
    else:
        slot=descriptor_slot(holder)
        getter,data=p.block('getter'),p.block('prototype_field')
        p.branch(p.compare('eq',kind,c(C['JS_ASM_IC_LOAD_GETTER'],I8)),getter,data)
        p.at(getter)
        p.jump_native('property_accessor_'+op.name,
                      c(C['JS_ASM_PROP_GETSET']<<C['JS_ASM_SHAPE_PROP_FLAGS_SHIFT'],I32),slot)
        p.at(data);data_result(slot)
    p.at(pending)
    # Only a watched prototype AUTOINIT fallback carries a cell here. A
    # genuine unsupported/OOM fallback remains unobserved and takes its usual
    # lookup. Never dereference a weak holder on this refresh-only path.
    p.guard(p.compare('eq',kind,c(C['JS_ASM_IC_FALLBACK'],I8)),fallback)
    watched=p.load(handler,C['JS_ASM_IC_VALIDITY'],P)
    p.guard(p.compare('ne',watched,c(0,P)),fallback)
    p.branch(p.compare('eq',p.load(watched,C['JS_ASM_IC_CELL_VALID'],I32),c(0,I32)),miss,fallback)
    p.at(fallback);p.end('native_ic_fallback',atom)
    p.at(miss);p.end('native_ic_miss',atom)
    return [p.build()]


def verify_weak_holder(p,b,i,fail,definitions,dom):
    """Require the exact cell's nonnull and live guards before a weak load."""
    from native_ir import P
    from generate import C
    if not p.spec.service.startswith('property_ic_') or len(i.args)!=1 or i.args[0].type!=P or i.result.type!=P:
        fail(b,'weak IC holder requires its declared property continuation')
    cell=i.args[0]
    def definition(v):return None if v.constant else definitions[v.id][2]
    def load_at(v,base,offset):
        d=definition(v)
        if not d or d.op!='load':return False
        a=definition(d.args[0])
        return bool(a and a.op=='address' and a.args==(base,c(0)) and a.attrs==dict(scale=1,offset=offset))
    d=definition(cell)
    address=definition(d.args[0]) if d and d.op=='load' else None
    parameter=definition(address.args[0]) if address and address.op=='address' else None
    if not (parameter and parameter.op=='native_parameter' and parameter.attrs['index']==0 and
            load_at(cell,parameter.result,C['JS_ASM_IC_VALIDITY'])):
        fail(b,'weak IC cell must come from its guarded feedback handler')
    def true_dominates(block):
        pending=[p.entry];seen=set()
        while pending:
            current=pending.pop()
            if current in seen:continue
            if current is b:return False
            seen.add(current);t=current.terminator
            successors=t.args[1:] if t.op=='branch' else t.args if t.op=='jump' else ()
            pending.extend(target for n,target in enumerate(successors) if current is not block or n!=0)
        return True
    nonnull=live=False
    for block in p.blocks:
        t=block.terminator
        if t.op!='branch' or not true_dominates(block):continue
        check=definition(t.args[0])
        if not check or check.op!='compare':continue
        for a,z in [check.args,tuple(reversed(check.args))]:
            if check.attrs['predicate']=='ne' and a==cell and z==c(0,P):nonnull=True
            if check.attrs['predicate']=='eq' and z==c(1,I32) and load_at(a,cell,C['JS_ASM_IC_CELL_VALID']):live=True
    if not(nonnull and live):fail(b,'weak IC holder requires nonnull and live validity guards')
