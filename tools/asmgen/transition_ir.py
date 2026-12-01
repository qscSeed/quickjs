"""Allocating store ICs: guarded recipe, borrowing allocator, IR publication.

The original value/key/receiver stay on the VM stack across allocation. The
allocator returns zero (exception), one (decline without mutation), or a fresh
initialized slot. No cache pointer or unmaterialized owner survives the call.
"""
from ir import Builder,I8,I16,I32,I64,OBJECT,IC_HANDLER,IC_CELL,SLOT,c


def valid(p):
    return (p.spec.family=='service_plan' and p.spec.name in ('put_field','put_array_el') and
            p.entry_abi=='transition' and p.phase in ('result','fallback'))


def symbol(spec,phase):return 'qjs_bc_resume_transition_'+phase+'_'+spec.name


def guarded(g,C,handler,atom,obj,miss):
    g.guard(g.compare('eq',g.load_field('handler.kind',handler),c(C['JS_ASM_IC_STORE_TRANSITION'],I8)),miss)
    g.guard(g.compare('eq',g.load_field('object.class',obj),c(C['JS_ASM_CLASS_OBJECT'],I16)),miss)
    g.guard(g.compare('eq',g.binary('and',g.load_field('object.flags',obj),c(10,I8)),c(2,I8)),miss)
    cell=g.load_field('handler.validity',handler)
    g.guard(g.compare('ne',cell,c(0,IC_CELL)),miss)
    g.guard(g.compare('eq',g.load_field('cell.valid',cell),c(1,I32)),miss)
    g.end('store_transition',handler,atom,obj)


def describe(spec,C,phase):
    from heap_ir import replace
    from service_plans import PLANS,arguments
    g=Builder(spec,entry_abi='transition');g.phase=phase
    if phase=='fallback':
        atom=g.emit('transition_atom',I32) if spec.name=='put_field' else None
        g.end('service',*arguments(g,PLANS[spec.name],atom))
    else:
        result=g.emit('transition_result',I64)
        error,decline=g.block('allocation_exception'),g.block('allocation_declined')
        g.guard(g.compare('ne',result,c(0)),error)
        g.guard(g.compare('ne',result,c(1)),decline)
        receiver=g.inputs[-1]
        g.guard(g.tag_in(receiver,{-1}),decline)
        slot=g.emit('transition_slot',SLOT,result,receiver)
        replace(g,slot,g.move_operand(g.inputs[0]),receiver,keyed=spec.name=='put_array_el')
        g.at(error).end('transition_raise')
        g.at(decline).end('transition_decline')
    return g.build()


def true_edge_dominates(p,b,predecessor):
    pending=[p.entry];seen=set()
    while pending:
        block=pending.pop()
        if block in seen:continue
        if block is b:return False
        seen.add(block);t=block.terminator
        successors=t.args[1:] if t.op=='branch' else t.args if t.op=='jump' else ()
        pending.extend(target for n,target in enumerate(successors) if block is not predecessor or n!=0)
    return True


def verify_instruction(p,b,i,fail,definitions):
    if not valid(p):fail(b,'transition operation requires its declared allocation continuation')
    if i.op in ('transition_atom','transition_result'):
        if i.args or i.result.type!=(I32 if i.op=='transition_atom' else I64):fail(b,'transition ABI scalar mismatch')
        if (i.op=='transition_atom' and (p.phase!='fallback' or p.spec.name!='put_field') or
            i.op=='transition_result' and p.phase!='result'):fail(b,'transition scalar differs from its phase')
        return
    if (p.phase!='result' or len(i.args)!=2 or i.args[0].type!=I64 or
        i.args[1]!=p.inputs[-1] or i.result.type!=SLOT):fail(b,'allocated slot requires its original receiver')
    status=i.args[0]
    origin=definitions.get(status.id) if not status.constant else None
    if not origin or origin[2].op!='transition_result':fail(b,'allocated slot must come from its allocator result')
    excluded=set()
    for block in p.blocks:
        t=block.terminator
        if t.op!='branch' or not true_edge_dominates(p,b,block):continue
        compare=definitions.get(t.args[0].id)
        if compare and compare[2].op=='compare' and compare[2].attrs['predicate']=='ne':
            a,z=compare[2].args
            if a==status and z.constant:excluded.add(z.literal)
    if not {0,1}<=excluded:fail(b,'allocated slot requires non-error and non-decline true-edge guards')


def verify_terminal(p,b,t,fail,definitions):
    if t.op!='store_transition':
        if not valid(p) or p.phase!='result' or t.args:fail(b,'transition exit must preserve its original stack')
        return
    from feedback_ir import verify_handler_guards
    if (p.spec.family!='service_plan' or p.spec.name not in ('put_field','put_array_el') or
        p.entry_abi not in ('stack','keyed') or len(t.args)!=3 or
        tuple(v.type for v in t.args)!=(IC_HANDLER,I32,OBJECT)):
        fail(b,'transition entry requires its guarded store handler')
    handler,atom,obj=t.args
    origin=definitions.get(atom.id) if not atom.constant else None
    if not origin or origin[2].op!=('decode' if p.spec.name=='put_field' else 'normalized_atom'):
        fail(b,'transition must preserve its original property key')
    verify_handler_guards(p,b,obj,handler,p.inputs[-1],fail,definitions,'JS_ASM_IC_STORE_TRANSITION')
    def d(v):return None if v.constant else definitions[v.id][2]
    def field(v,name,base):
        i=d(v);return bool(i and i.op=='field' and i.attrs['field']==name and i.args==(base,))
    nonnull=False;live=False;ordinary=False;extensible=False
    for block in p.blocks:
        t=block.terminator
        if t.op!='branch' or not true_edge_dominates(p,b,block):continue
        compare=d(t.args[0])
        if not compare or compare.op!='compare':continue
        for a,z in (compare.args,compare.args[::-1]):
            predicate=compare.attrs['predicate']
            if predicate=='ne' and field(a,'handler.validity',handler) and z==c(0,IC_CELL):nonnull=True
            if predicate=='eq' and z==c(1,I32):
                check=d(a)
                if check and check.op=='field' and check.attrs['field']=='cell.valid' and field(check.args[0],'handler.validity',handler):live=True
            if predicate=='eq' and field(a,'object.class',obj):
                from generate import C
                if z==c(C['JS_ASM_CLASS_OBJECT'],I16):ordinary=True
            masked=d(a)
            if (predicate=='eq' and z==c(2,I8) and masked and masked.op=='and' and
                masked.args[1]==c(10,I8) and field(masked.args[0],'object.flags',obj)):extensible=True
    if not (nonnull and live and ordinary and extensible):fail(b,'transition requires a valid cell and extensible ordinary receiver')


def verify_cell_load(p,b,i,fail,definitions):
    if p.spec.name not in ('put_field','put_array_el') or p.entry_abi not in ('stack','keyed'):
        fail(b,'transition validity read requires its store probe')
    cell=i.args[0]
    origin=definitions.get(cell.id) if not cell.constant else None
    if not origin or origin[2].op!='field' or origin[2].attrs['field']!='handler.validity':
        fail(b,'transition validity must belong to its handler')
    for block in p.blocks:
        t=block.terminator
        if t.op!='branch' or not true_edge_dominates(p,b,block):continue
        compare=definitions.get(t.args[0].id)
        if (compare and compare[2].op=='compare' and compare[2].attrs['predicate']=='ne' and
            compare[2].args in ((cell,c(0,IC_CELL)),(c(0,IC_CELL),cell))):return
    fail(b,'transition validity load requires a nonnull true-edge guard')


def instruction(f,i,lhs):
    if i.op=='transition_result':f.assign(lhs,'or i64 %entry_payload, 0')
    elif i.op=='transition_slot':f.assign(lhs,f'inttoptr {f.typed(i.args[0])} to ptr')
    else:
        md=f.m.md('!{!"x20"}')
        bits=f.assign(f.temp(),f'call i64 @llvm.read_register.i64(metadata {md})')
        base=f.assign(f.temp(),f'inttoptr i64 {bits} to ptr');f.register_bases['x20']=base
        pointer=f.gep(base,-8);f.assign(lhs,f'load i32, ptr {pointer}, align 1')


def terminal(f,t):
    if t.op=='store_transition':
        if f.cached:f.store_value('%vmsp',-16,'%entry_payload','%entry_tag')
        handler=f.assign(f.temp(),f'ptrtoint {f.typed(t.args[0])} to i64')
        receiver=f.assign(f.temp(),f'ptrtoint {f.typed(t.args[2])} to i64')
        f.terminal('transition_allocate',['b '+f.m.symbol('qjs_bc_transition_allocate_'+f.spec.name)],
                   [('x1',receiver),('x2','-1'),('x3',handler)])
    else:
        target='qjs_bc_raise' if t.op=='transition_raise' else symbol(f.spec,'fallback')
        f.terminal(t.op,['b '+f.m.symbol(target)])


def bridges(ops,export,sym):
    from frames import publish_state
    return ''.join(export('qjs_bc_transition_allocate_'+op.name)+publish_state()+
                   '    CALL_C js_asm_store_transition\n    b '+sym(symbol(op,'result'))+'\n'
                   for op in ops if op.name in ('put_field','put_array_el'))
