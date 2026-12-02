"""Heap stores publish the moved owner before releasing the replaced value."""
from ir import Builder,JSValue,I1,I8,I16,I32,I64,OBJECT,PROPERTY,SLOT,TupleType,c


def replace(g,slot,value,receiver,initialize=False,keyed=False):
    pair=g.emit('heap_replace',TupleType((I64,I64)),slot,value,receiver,initialize=initialize,keyed=keyed)
    previous=JSValue(g.emit('extract',I64,pair,index=0),g.emit('extract',I64,pair,index=1),
                     'replaced','heap.'+str(pair.id))
    g.end('keyed_heap_complete' if keyed else 'heap_complete',previous)


def describe_heap(spec,constants):
    from service_plans import PLANS,arguments
    plan=PLANS[spec.name];g=Builder(spec)
    decoded=g.decode(spec.decoder) if spec.decoder else None
    feedback_index=g.emit('feedback_index',I32)
    slow=g.block('property_service')
    receiver=g.inputs[1 if spec.name=='put_field' else 2]
    g.guard(g.tag_in(receiver,{-1}),slow)
    obj=g.pointer(receiver,OBJECT)
    if spec.name=='put_field':
        fallback=g.block('ic_original_store')
        from feedback_ir import probe
        from transition_ir import guarded
        probe(g,constants,receiver,obj,fallback,slow,
              lambda slot:replace(g,slot,g.move_operand(g.inputs[0]),receiver),store=True,atom=decoded,feedback_index=feedback_index,
              special=lambda handler,guard:guarded(g,constants,handler,decoded,obj,slow))
        g.at(fallback)
        shape=g.load_field('object.shape',obj)
        mask=g.load_field('shape.mask',shape)
        bucket=g.cast('zext',g.binary('and',decoded,mask),I64)
        hashbase=g.address(shape,c(0),offset=constants['JS_ASM_SHAPE_HASH_TABLE'])
        first=g.load(g.address(hashbase,bucket,4),I32)
        count=g.binary('add',g.cast('zext',mask,I64),c(1))
        properties=g.address(hashbase,count,4,kind=PROPERTY)
        entry=g.current;lookup,candidate,collision,found=[g.block(n) for n in ('hash_chain','candidate','collision','own_property')]
        g.jump(lookup);g.at(lookup)
        index=g.merge(I32,[(first,entry)])
        g.branch(g.compare('eq',index,c(0,I32)),slow,candidate)
        g.at(candidate)
        offset=g.cast('zext',g.binary('sub',index,c(1,I32)),I64)
        prop=g.address(properties,offset,constants['JS_ASM_SHAPE_PROP_SIZE'],kind=PROPERTY)
        flags=g.load_field('property.flags',prop)
        g.branch(g.compare('eq',g.load_field('property.atom',prop),decoded),found,collision)
        g.at(collision);next_index=g.binary('and',flags,c(constants['JS_ASM_SHAPE_PROP_NEXT_MASK'],I32));g.jump(lookup)
        g.add_incoming(index,next_index,collision);g.at(found)
        shift=constants['JS_ASM_SHAPE_PROP_FLAGS_SHIFT']
        ordinary=g.compare('eq',g.binary('and',flags,c((constants['JS_ASM_PROP_TMASK']|8)<<shift,I32)),c(0,I32))
        writable=g.compare('ne',g.binary('and',flags,c(2<<shift,I32)),c(0,I32))
        g.guard(g.binary('and',ordinary,writable),slow)
        slot=g.address(g.load_field('object.values',obj),offset,constants['JS_ASM_VALUE_SIZE'],kind=SLOT)
        replace(g,slot,g.move_operand(g.inputs[0]),receiver)
    else:
        keyed_entry=g.block('keyed_ic_store')
        key=g.inputs[1];g.guard(g.tag_in(key,{0}),keyed_entry)
        dense,typed=g.block('dense_array'),g.block('typed_array')
        class_id=g.load_field('object.class',obj)
        g.branch(g.compare('eq',class_id,c(constants['JS_ASM_CLASS_ARRAY'],I16)),dense,typed)
        g.at(dense)
        index=g.read(key,'int');count=g.load_field('array.count',obj)
        existing,append=g.block('existing_element'),g.block('append_element')
        g.branch(g.compare('ult',index,count),existing,append)
        g.at(existing)
        slot=g.address(g.load_field('array.values',obj),g.cast('zext',index,I64),16,kind=SLOT)
        replace(g,slot,g.move_operand(g.inputs[0]),receiver)
        g.at(append);g.guard(g.compare('eq',index,count),slow)
        flags=g.load_field('object.flags',obj)
        g.guard(g.compare('eq',g.binary('and',flags,c(18,I8)),c(18,I8)),slow)
        shape=g.load_field('object.shape',obj);prototype=g.load_field('shape.prototype',shape)
        check_proto,extend=g.block('check_prototype'),g.block('extend_array')
        g.branch(g.compare('eq',prototype,c(0,OBJECT)),extend,check_proto)
        g.at(check_proto)
        g.guard(g.compare('ne',g.binary('and',g.load_field('object.flags',prototype),c(1,I8)),c(0,I8)),slow)
        g.jump(extend);g.at(extend)
        lengths=g.load_field('object.values',obj)
        length_tag=g.emit('load_tag',I64,lengths);g.guard(g.compare('eq',length_tag,c(0)),slow)
        next_count=g.binary('add',index,c(1,I32))
        g.guard(g.compare('ule',next_count,g.load_field('array.capacity',obj)),slow)
        length=g.cast('trunc',g.emit('load_payload',I64,lengths),I32)
        keep_length,grow_length,store=g.block('keep_length'),g.block('grow_length'),g.block('install_element')
        g.branch(g.compare('ule',next_count,length),keep_length,grow_length)
        g.at(keep_length).jump(store)
        g.at(grow_length)
        mask=g.load_field('shape.mask',shape)
        properties=g.address(shape,g.binary('add',g.cast('zext',mask,I64),c(1)),4,constants['JS_ASM_SHAPE_SIZE'],PROPERTY)
        propflags=g.load_field('property.flags',properties)
        g.guard(g.compare('ne',g.binary('and',propflags,c(2<<constants['JS_ASM_SHAPE_PROP_FLAGS_SHIFT'],I32)),c(0,I32)),slow)
        g.emit('array_length_store',I1,lengths,g.immediate(next_count,0),receiver,length_tag)
        g.jump(store);g.at(store)
        g.emit('array_count_store',I1,obj,next_count,receiver)
        slot=g.address(g.load_field('array.values',obj),g.cast('zext',index,I64),16,kind=SLOT)
        replace(g,slot,g.move_operand(g.inputs[0]),receiver,True)
        from typed_store import describe
        g.at(typed);describe(g,constants,obj,class_id,slow,non_typed=keyed_entry)
        g.at(keyed_entry).end('keyed_start')
    g.at(slow).end('service',*arguments(g,plan,decoded))
    return g.build()


def verify_instruction(program,b,i,fail,definitions,dom):
    if program.spec.name not in ('put_field','put_array_el') or program.spec.family!='service_plan' or program.entry_abi not in ('stack','keyed','transition'):fail(b,'heap update requires its declared store operation')
    def rooted(pointer,receiver,fields):
        if pointer.constant:return False
        origin=definitions[pointer.id][2]
        if origin.op=='transition_slot':
            return program.entry_abi=='transition' and program.phase=='result' and origin.args[1]==receiver
        if origin.op=='ic_property_slot':
            return origin.args[2]==receiver and origin.attrs.get('store') is True
        if origin.op=='address':return rooted(origin.args[0],receiver,fields)
        if origin.op!='field' or origin.attrs.get('field') not in fields:return False
        base=origin.args[0]
        return not base.constant and definitions[base.id][2].op=='operand_pointer' and definitions[base.id][2].args==(receiver,)
    def true_edge_dominates(predecessor):
        # A true-successor block can dominate the store even when the false
        # edge also reaches it. Require the condition's true EDGE itself.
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
    if i.op=='heap_replace':
        if len(i.args)!=3 or i.args[0].type!=SLOT or not isinstance(i.args[1],JSValue) or i.args[1].ownership!='input' or i.args[1].token!='input.0' or i.args[2]!=program.inputs[-1] or i.result.type!=TupleType((I64,I64)):fail(b,'heap replacement must move its input into a receiver-owned slot')
        if not rooted(i.args[0],i.args[2],{'object.values'} if program.spec.name=='put_field' else {'array.values'}):fail(b,'heap store destination must be rooted in its receiver')
        if i.attrs.get('keyed'):
            destination=definitions[i.args[0].id][2]
            if program.spec.name!='put_array_el' or i.attrs.get('initialize') or destination.op not in ('ic_property_slot','transition_slot'):
                fail(b,'keyed replacement requires its guarded own-property slot')
        if i.attrs.get('initialize') and program.spec.name!='put_array_el':fail(b,'only new array elements may skip the replaced-owner read')
        if i.attrs.get('initialize'):
            # A fresh element has no old owner. Prove the append boundary rather
            # than accepting a flag which could suppress an existing release.
            receiver=i.args[2]
            def key_read(v):
                d=definitions.get(v.id) if not v.constant else None
                return bool(d and d[2].op=='operand' and d[2].args==(program.inputs[1],) and d[2].attrs.get('kind')=='int')
            def old_count(v):
                d=definitions.get(v.id) if not v.constant else None
                if not d or d[2].op!='field' or d[2].attrs.get('field')!='array.count':return False
                base=definitions.get(d[2].args[0].id)
                return bool(base and base[2].op=='operand_pointer' and base[2].args==(receiver,))
            destination=definitions[i.args[0].id][2]
            element=definitions.get(destination.args[1].id) if destination.op=='address' and not destination.args[1].constant else None
            fresh_index=bool(element and element[2].op=='zext' and key_read(element[2].args[0]) and
                             destination.attrs['scale']==16 and destination.attrs['offset']==0)
            boundary=False
            for predecessor in dom[b]:
                term=predecessor.terminator
                if term.op!='branch' or term.args[1] not in dom[b] or term.args[0].constant:continue
                condition=definitions[term.args[0].id][2]
                if condition.op=='compare' and condition.attrs.get('predicate')=='eq':
                    left,right=condition.args
                    if key_read(left) and old_count(right) and true_edge_dominates(predecessor):boundary=True
            updates=[(block,n,inst) for block in program.blocks for n,inst in enumerate(block.instructions)
                     if inst.op=='array_count_store' and inst.args[2]==receiver]
            position=next(n for n,inst in enumerate(b.instructions) if inst is i)
            valid_update=False
            if len(updates)==1:
                block,n,update=updates[0]
                value=definitions.get(update.args[1].id)
                if value and value[2].op=='add':
                    left,right=value[2].args
                    valid_update=(block in dom[b] and (block!=b or n<position) and key_read(left) and right.constant and right.literal==1)
            if not fresh_index or not boundary or not valid_update:fail(b,'fresh array slot requires a guarded append and its count update')
    elif i.op=='array_count_store':
        if program.spec.name!='put_array_el' or len(i.args)!=3 or i.args[0].type!=OBJECT or i.args[1].type!=I32 or i.args[2]!=program.inputs[2] or i.result.type!=I1:fail(b,'array count update ABI mismatch')
    elif program.spec.name!='put_array_el' or len(i.args)!=4 or i.args[0].type!=SLOT or not isinstance(i.args[1],JSValue) or i.args[1].ownership!='immediate' or not i.args[1].tag.constant or i.args[1].tag.literal or i.args[2]!=program.inputs[2] or i.result.type!=I1:fail(b,'array length must remain an immediate integer')
    if i.op=='array_length_store':
        pointer,_,receiver,tag=i.args
        if not rooted(pointer,receiver,{'object.values'}):fail(b,'array length destination must belong to its receiver')
        origin=definitions.get(tag.id)
        if tag.constant or not origin or origin[2].op!='load_tag' or origin[2].args!=(pointer,):fail(b,'array length guard must classify its previous slot value')
        guarded=False
        for predecessor in dom[b]:
            term=predecessor.terminator
            if term.op!='branch' or term.args[1] not in dom[b] or term.args[0].constant:continue
            condition=definitions[term.args[0].id][2]
            if condition.op=='compare' and condition.attrs.get('predicate')=='eq' and condition.args[0]==tag and condition.args[1].constant and condition.args[1].literal==0 and true_edge_dominates(predecessor):guarded=True
        if not guarded:fail(b,'array length replacement must prove its previous value is an integer')
