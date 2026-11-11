"""Local numeric fast paths, with callback-safe typed conversion protocols."""
from dataclasses import replace
from operations import Operation
from ir import Builder,JSValue,FrameRoot,I1,I32,I64,F64,c,CompileError

NAMES=('inc_loc','dec_loc','add_loc')

def local_operations():return [Operation(n,'local_numeric',int(n=='add_loc'),push_count=0,bank='locals',decoder='u8') for n in NAMES]

def describe_local(spec):
    g=Builder(spec);idx=g.decode('u8');slot=g.frame_slot('locals',g.cast('zext',idx,I64));old=g.load_value(slot,FrameRoot('locals'))
    slow=g.block('coercion')
    if spec.name!='add_loc':
        g.guard(g.compare('eq',old.tag,c(0)),slow)
        result,overflow=g.checked('add' if spec.name=='inc_loc' else 'sub',g.cast('trunc',old.payload,I32),c(1,I32))
        g.guard(g.compare('eq',overflow,c(False,I1)),slow);g.end('local_number_store',slot,g.immediate(result,0))
    else:
        integer,floating=g.block('integer_local'),g.block('float_local')
        ints=g.binary('and',g.compare('eq',old.tag,c(0)),g.tag_in(g.inputs[0],{0}));g.branch(ints,integer,floating)
        g.at(integer);a,b=g.cast('trunc',old.payload,I32),g.read(g.inputs[0],'int');result,overflow=g.checked('add',a,b)
        overflowed,exact=g.block('overflowed_local'),g.block('exact_local');g.branch(overflow,overflowed,exact)
        g.at(exact).end('local_number_store',slot,g.immediate(result,0))
        g.at(overflowed);result=g.binary('fadd',g.cast('sitofp',a,F64),g.cast('sitofp',b,F64));g.end('local_number_store',slot,g.immediate(g.cast('bitcast',result,I64),8))
        g.at(floating);g.guard(g.binary('and',g.compare('eq',old.tag,c(8)),g.tag_in(g.inputs[0],{8})),slow)
        result=g.binary('fadd',g.cast('bitcast',old.payload,F64),g.read(g.inputs[0],'float'));g.end('local_number_store',slot,g.immediate(g.cast('bitcast',result,I64),8))
    g.at(slow).end('local_coerce',idx)
    return g.build()


def verify_terminal(program,b,t,fail,definitions,dom):
    if program.spec.family!='local_numeric':fail(b,'undeclared local arithmetic boundary')
    if t.op=='local_coerce':
        if len(t.args)!=1 or t.args[0].type!=I32 or definitions[t.args[0].id][2].op!='decode':fail(b,'local conversion requires its decoded index')
        return
    if len(t.args)!=2:fail(b,'local arithmetic needs its slot and numeric value')
    pointer,value=t.args
    if value.ownership!='immediate' or not value.tag.constant or value.tag.literal not in (0,8):fail(b,'local arithmetic must publish an immediate number')
    origin=definitions.get(pointer.id)
    if not origin or origin[2].op!='frame_slot' or origin[2].attrs['bank']!='locals':fail(b,'local arithmetic destination must be its local slot')
    def constraints(v):
        if v.constant:return []
        i=definitions[v.id][2]
        return [*constraints(i.args[0]),*constraints(i.args[1])] if i.op=='and' else [i]
    def true_edge_dominates(before):
        pending=[program.entry];seen=set()
        while pending:
            node=pending.pop()
            if node in seen:continue
            if node is b:return False
            seen.add(node);term=node.terminator
            targets=term.args[1:] if term.op=='branch' else term.args if term.op=='jump' else ()
            pending.extend(target for j,target in enumerate(targets) if not (node is before and j==0))
        return True
    old_tags=set();input_tags=set()
    for predecessor in dom[b]:
        term=predecessor.terminator
        if term.op!='branch' or term.args[1] not in dom[b] or not true_edge_dominates(predecessor):continue
        for i in constraints(term.args[0]):
            if i.op=='compare' and i.attrs['predicate']=='eq' and i.args[1].constant and i.args[1].literal in (0,8) and not i.args[0].constant:
                load=definitions[i.args[0].id][2]
                if load.op=='load_tag' and load.args==(pointer,):old_tags.add(i.args[1].literal)
            if program.inputs and i.op=='tag_in' and i.args==(program.inputs[0],) and i.attrs['tags']<={0,8}:input_tags|=i.attrs['tags']
    if not old_tags or program.spec.pop and not input_tags:fail(b,'local arithmetic cannot discard a reference without numeric guards')


def slow_graph(spec,cst):
    from protocol_ir import Graph,E,V,P,N,W,service
    p=Graph(replace(spec,family='protocol',decoder=None))
    p.declare('cell0',V);p.declare('cell1',V)
    idx=p.set('index',E(W,'entry_word'))
    slot=p.set('local_slot',p.addptr(p.reg('locals'),p.binary('mul',p.cast(idx,N),16)))
    p.cell('cell0',p.load(slot),False)
    if spec.name=='add_loc':
        p.sp(-16);p.cell('cell1',p.vm(0),True)
        concat,coerce=p.block('string_concat'),p.block('coerce_add')
        strings=p.binary('and',p.eq(p.tag(p.load(p.fieldptr('cell0'))),cst['JS_ASM_TAG_STRING']),p.eq(p.tag(p.load(p.fieldptr('cell1'))),cst['JS_ASM_TAG_STRING']))
        p.branch(strings,concat,coerce);p.at(concat)
        success=p.call('concat_in_place',p.cast(p.bits(p.load(p.fieldptr('cell0'))),P),p.load(p.fieldptr('cell1')),out='in_place')
        inplace,fallback=p.block('in_place_done'),p.block('concat_copy');p.branch(p.ne(success,0),inplace,fallback)
        p.at(inplace);p.release(p.load(p.fieldptr('cell1')));p.finish()
        p.at(fallback);copy=p.retain(p.load(p.fieldptr('cell0')),'copy');p.cell('cell0',copy,True)
        result=p.call('local_concat',p.load(p.fieldptr('cell0')),p.load(p.fieldptr('cell1')),out='result')
        error=p.block('concat_error');p.check(result,error);commit(p,slot,result);p.finish();p.at(error);p.release(result);p.error()
        p.at(coerce)
    copy=p.retain(p.load(p.fieldptr('cell0')),'copy');p.cell('cell0',copy,True)
    key='local_add' if spec.name=='add_loc' else 'local_inc' if spec.name=='inc_loc' else 'local_dec'
    status=p.call(key,p.addptr(p.fieldptr('cell0'),32 if spec.name=='add_loc' else 16),out='status')
    p.emit('external_cell','cell0',key)
    failed=p.block('conversion_failed');p.check(status,failed)
    commit(p,slot,p.load(p.fieldptr('cell0')));p.finish()
    p.at(failed);p.release(p.load(p.fieldptr('cell0')));p.error()
    return p


def commit(p,slot,value):
    old=p.set('replaced_local',p.load(slot),True)
    p.write(slot,value)
    p.release(old)


def register_services():
    from protocol_ir import service,V,P,W
    service('concat_in_place','js_asm_local_concat_in_place',W,(P,V))
    service('local_concat','js_asm_local_concat',V,(V,V),consumes=(0,1))
    for key,name in [('local_add','js_asm_local_add_cells'),('local_inc','js_asm_local_cells_inc_loc'),('local_dec','js_asm_local_cells_dec_loc')]:service(key,name,W,(P,))
register_services()
