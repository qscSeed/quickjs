"""Direct bytecode-site feedback and structurally guarded property slots.

All cache hits are ordinary IR loads and owner operations. Only cold recording
crosses a C bridge; unsupported/disabled feedback reuses the original IR lookup.
"""
from ir import (I1,I8,I16,I32,I64,OBJECT,SLOT,FEEDBACK,FEEDBACK_SLOT,
                IC_HANDLER,FrameRoot,c)


def field_entry(spec,C):
    from ir import Builder,BYTES
    g=Builder(spec);receiver=g.inputs[0];atom=g.emit('atom',I32)
    object_=g.block('ic_object');primitive=g.block('ic_primitive')
    fallback,miss=g.block('ic_original_lookup'),g.block('ic_record_miss')
    g.branch(g.tag_in(receiver,{-1}),object_,primitive)
    g.at(object_);obj=g.pointer(receiver,OBJECT)
    probe(g,C,receiver,obj,fallback,miss,
          lambda slot:g.finish(g.retain(g.load_value(slot,receiver))))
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


def probe(g,C,receiver,obj,fallback,miss,on_hit,store=False):
    shape_id=g.load_field('shape.identity',g.load_field('object.shape',obj))
    g.guard(g.compare('ne',shape_id,c(0)),fallback)
    g.borrow_roots.add(FrameRoot('feedback').owner)
    feedback=g.emit('frame_feedback',FEEDBACK)
    g.guard(g.compare('ne',feedback,c(0,FEEDBACK)),miss)
    bias=g.load_field('feedback.bias',feedback)
    g.guard(g.compare('ne',bias,c(0)),fallback)
    pc=g.emit('feedback_pc',I64)
    address=g.binary('add',bias,g.binary('shl',pc,c(2)))
    from ir import BYTES
    entry=g.load(g.cast('inttoptr',address,BYTES),I32)
    g.guard(g.compare('ne',entry,c(0,I32)),fallback)
    slot=g.address(feedback,g.cast('zext',entry,I64),kind=FEEDBACK_SLOT)
    primary=g.address(slot,c(0),offset=C['JS_ASM_IC_PRIMARY'],kind=IC_HANDLER)
    secondary=g.block('ic_secondary')
    wanted=C['JS_ASM_IC_STORE_FIELD' if store else 'JS_ASM_IC_LOAD_FIELD']

    def attempt(handler,next_):
        g.guard(g.compare('eq',shape_id,g.load_field('handler.shape',handler)),next_)
        cls=g.load_field('object.class',obj)
        tag=g.binary('or',g.cast('zext',cls,I32),c(wanted<<16,I32))
        fast,other=g.block('ic_direct_slot'),g.block('ic_other_handler')
        g.branch(g.compare('eq',g.load_field('handler.guard',handler),tag),fast,other)
        g.at(other)
        g.guard(g.compare('eq',cls,g.load_field('handler.class',handler)),next_)
        g.jump(fallback)
        g.at(fast)
        checked=g.emit('ic_property_slot',SLOT,obj,handler,receiver,store=store)
        on_hit(checked)

    attempt(primary,secondary)
    g.at(secondary)
    state=g.load_field('ic.state',slot)
    poly,other=g.block('ic_polymorphic'),g.block('ic_other_state')
    g.branch(g.compare('eq',state,c(C['JS_ASM_IC_POLYMORPHIC'],I8)),poly,other)
    g.at(other)
    disabled=g.binary('or',g.compare('eq',state,c(C['JS_ASM_IC_MEGAMORPHIC'],I8)),
                      g.compare('eq',state,c(C['JS_ASM_IC_GENERIC'],I8)))
    g.branch(disabled,fallback,miss)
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
    if program.entry_abi!='stack' or not (program.spec.family=='field' or
            program.spec.family=='service_plan' and program.spec.name=='put_field'):
        fail(b,'feedback is restricted to property-handler entries')
    if i.op in ('frame_feedback','feedback_pc'):
        if i.args or i.result.type!=(FEEDBACK if i.op=='frame_feedback' else I64):
            fail(b,'invalid feedback frame/PC snapshot')
        if i.op=='feedback_pc':
            position=next(n for n,x in enumerate(b.instructions) if x is i)
            if not any(d.op in ('atom','decode') and block in dom[b] and
                       (block is not b or n<position)
                       for block in program.blocks for n,d in enumerate(block.instructions)):
                fail(b,'feedback PC must follow its completed operand decode')
        return
    if len(i.args)!=3 or i.result.type!=SLOT or i.args[0].type!=OBJECT or i.args[1].type!=IC_HANDLER:
        fail(b,'cached property slot requires its receiver and handler')
    obj,handler,receiver=i.args
    store=program.spec.name=='put_field'
    if i.attrs.get('store')!=store or receiver!=program.inputs[1 if store else 0]:
        fail(b,'cached property slot must preserve its original receiver')
    def definition(v):return None if v.constant else definitions[v.id][2]
    def metadata(v):
        d=definition(v)
        if not d:return False
        if d.op=='frame_feedback':return True
        if d.op=='address':return metadata(d.args[0])
        return d.op=='field' and d.attrs['field']=='ic.polymorphic' and metadata(d.args[0])
    if not metadata(handler):fail(b,'cache handler must originate in its feedback vector')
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
    shape=False;class_=False;kind=False;nonzero=False
    from generate import C
    expected=C['JS_ASM_IC_STORE_FIELD' if store else 'JS_ASM_IC_LOAD_FIELD']
    for block in program.blocks:
        t=block.terminator
        if t.op!='branch' or not true_dominates(block):continue
        compare=definition(t.args[0])
        if not compare or compare.op!='compare':continue
        left,right=compare.args
        for a,z in [(left,right),(right,left)]:
            predicate=compare.attrs['predicate']
            if predicate=='eq' and field(a,'handler.shape',handler) and field(z,'shape.identity'):
                shape_field=definition(z);base=definition(shape_field.args[0])
                if base and base.op=='field' and base.attrs['field']=='object.shape' and base.args==(obj,):shape=True
            if predicate=='eq' and field(a,'handler.class',handler) and field(z,'object.class',obj):class_=True
            if predicate=='eq' and field(a,'handler.kind',handler) and z==c(expected,I8):kind=True
            if predicate=='eq' and field(a,'handler.guard',handler):
                tag=definition(z)
                if tag and tag.op=='or' and tag.args[1]==c(expected<<16,I32):
                    extended=definition(tag.args[0])
                    if extended and extended.op=='zext' and field(extended.args[0],'object.class',obj):
                        class_=True;kind=True
            if predicate=='ne' and field(a,'shape.identity') and z==c(0):
                base=definition(definition(a).args[0])
                if base and base.op=='field' and base.attrs['field']=='object.shape' and base.args==(obj,):nonzero=True
    if not (shape and class_ and kind and nonzero):
        fail(b,'cached slot requires nonzero layout, shape, class and handler-kind guards')


def terminal(f,t):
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
