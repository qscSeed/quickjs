"""Primitive TypedArray writes, with conversion before a single commit effect.

Coercions, detached/out-of-range views and unsupported element classes keep
their original C service. Both storage ABIs lower this same semantic graph.
"""
import json
from pathlib import Path
from ir import I1,I8,I16,I32,I64,F32,F64,BYTES,JSValue,c

TYPES=(('UINT8C',I8,1),('INT8',I8,1),('UINT8',I8,1),
       ('INT16',I16,2),('UINT16',I16,2),('INT32',I32,4),
       ('UINT32',I32,4),('FLOAT32',F32,4),('FLOAT64',F64,8))
CONSTANTS=json.loads(Path(__file__).with_name('contract.json').read_text())['constants']


def describe(g,constants,obj,class_id,slow,non_typed=None):
    from operations import as_number
    value,key,receiver=g.inputs
    typed=g.binary('and',g.compare('uge',class_id,c(constants['JS_ASM_CLASS_UINT8C_ARRAY'],I16)),
                   g.compare('ule',class_id,c(constants['JS_ASM_CLASS_FLOAT64_ARRAY'],I16)))
    g.guard(typed,non_typed or slow)
    index=g.read(key,'int')
    # Negative int keys and count zero on detached views both fail unsigned LT.
    g.guard(g.compare('ult',index,g.load_field('array.count',obj)),slow)
    for n,(kind,type,width) in enumerate(TYPES):
        store=g.block('store_'+kind.lower())
        other=slow if n==len(TYPES)-1 else g.block('check_next_store_type')
        g.branch(g.compare('eq',class_id,c(constants['JS_ASM_CLASS_'+kind+'_ARRAY'],I16)),store,other)
        g.at(store)
        if type in (F32,F64):
            scalar=as_number(g,value,slow)
            if type==F32:scalar=g.cast('fptrunc',scalar,F32)
        else:
            g.guard(g.tag_in(value,{0}),slow)
            scalar=g.read(value,'int')
            if kind=='UINT8C':
                scalar=g.choose(g.compare('slt',scalar,c(0,I32)),c(0,I32),scalar)
                scalar=g.choose(g.compare('sgt',scalar,c(255,I32)),c(255,I32),scalar)
            if type!=I32:scalar=g.cast('trunc',scalar,type)
        pointer=g.address(g.load_field('array.data',obj),g.cast('zext',index,I64),width)
        effect=g.emit('typed_store',I1,pointer,g.move_operand(value),receiver,scalar,kind=kind)
        g.end('typed_complete',effect)
        if other is not slow:g.at(other)


def verify_instruction(program,b,i,fail,definitions,dom):
    kinds={name:(type,width) for name,type,width in TYPES}
    kind=i.attrs.get('kind')
    if (program.spec.name!='put_array_el' or program.spec.family!='service_plan' or program.entry_abi!='stack' or
        len(i.args)!=4 or kind not in kinds or i.result.type!=I1):fail(b,'undeclared primitive typed store')
    pointer,value,receiver,scalar=i.args;type,width=kinds[kind]
    if (pointer.type!=BYTES or scalar.type!=type or not isinstance(value,JSValue) or
        value.ownership!='input' or value.token!='input.0' or receiver!=program.inputs[2]):
        fail(b,'typed store requires its input value, receiver and element type')
    def origin(v):return definitions[v.id][2] if not v.constant else None
    def key(v):
        d=origin(v)
        return d and d.op=='operand' and d.args==(program.inputs[1],) and d.attrs.get('kind')=='int'
    def field(v,name):
        d=origin(v)
        if not d or d.op!='field' or d.attrs.get('field')!=name:return False
        base=origin(d.args[0])
        return base and base.op=='operand_pointer' and base.args==(receiver,)
    address=origin(pointer)
    index=origin(address.args[1]) if address and address.op=='address' else None
    if not (address and address.op=='address' and field(address.args[0],'array.data') and
            index and index.op=='zext' and key(index.args[0]) and
            address.attrs['scale']==width and address.attrs['offset']==0):
        fail(b,'typed store address requires its receiver, original index and element width')
    def true_edge(predecessor):
        pending=[program.entry];seen=set()
        while pending:
            block=pending.pop()
            if block in seen:continue
            if block is b:return False
            seen.add(block);term=block.terminator
            successors=term.args[1:] if term.op=='branch' else term.args if term.op=='jump' else ()
            for n,successor in enumerate(successors):
                if block is predecessor and n==0:continue
                pending.append(successor)
        return True
    class_guard=bounds_guard=False
    for predecessor in dom[b]:
        term=predecessor.terminator
        if term.op!='branch':continue
        condition=origin(term.args[0])
        if not condition or condition.op!='compare':continue
        left,right=condition.args
        if (condition.attrs['predicate']=='eq' and field(left,'object.class') and right.constant and
            right.literal==CONSTANTS['JS_ASM_CLASS_'+kind+'_ARRAY'] and true_edge(predecessor)):class_guard=True
        if (condition.attrs['predicate']=='ult' and key(left) and field(right,'array.count') and
            true_edge(predecessor)):bounds_guard=True
    if not class_guard or not bounds_guard:fail(b,'typed store requires its exact class and unsigned bounds guard edges')


def verify_terminal(program,b,t,fail,definitions,dom):
    effect=definitions.get(t.args[0].id) if len(t.args)==1 and not t.args[0].constant else None
    if (program.spec.name!='put_array_el' or program.spec.family!='service_plan' or program.entry_abi!='stack' or
        not effect or effect[2].op!='typed_store' or effect[0] not in dom[b]):
        fail(b,'typed completion requires its committed primitive store')
