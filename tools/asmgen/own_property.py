"""Shared own-descriptor lookup and checked sparse-array data slots."""
from ir import I8,I16,I32,I64,OBJECT,PROPERTY,SLOT,c


def lookup(g,C,obj,atom,missing):
    shape=g.load_field('object.shape',obj)
    mask=g.load_field('shape.mask',shape)
    bucket=g.cast('zext',g.binary('and',atom,mask),I64)
    hashbase=g.address(shape,c(0),offset=C['JS_ASM_SHAPE_HASH_TABLE'])
    first=g.load(g.address(hashbase,bucket,4),I32)
    count=g.binary('add',g.cast('zext',mask,I64),c(1))
    properties=g.address(hashbase,count,4,kind=PROPERTY)
    entry=g.current
    loop,candidate,collision,found=[g.block(n) for n in ('hash_chain','candidate','collision','own_property')]
    g.jump(loop);g.at(loop)
    index=g.merge(I32,[(first,entry)])
    g.branch(g.compare('ne',index,c(0,I32)),candidate,missing)
    g.at(candidate)
    offset=g.cast('zext',g.binary('sub',index,c(1,I32)),I64)
    prop=g.address(properties,offset,C['JS_ASM_SHAPE_PROP_SIZE'],kind=PROPERTY)
    flags=g.load_field('property.flags',prop)
    g.branch(g.compare('eq',g.load_field('property.atom',prop),atom),found,collision)
    g.at(collision)
    next_index=g.binary('and',flags,c(C['JS_ASM_SHAPE_PROP_NEXT_MASK'],I32))
    g.jump(loop);g.add_incoming(index,next_index,collision);g.at(found)
    return prop,offset,flags


def sparse_slot(g,C,obj,key,receiver,missing,store=False):
    index=g.read(key,'int')
    g.guard(g.compare('eq',g.binary('and',g.load_field('object.flags',obj),c(16,I8)),c(0,I8)),missing)
    g.guard(g.compare('sge',index,c(0,I32)),missing)
    atom=g.binary('or',index,c(0x80000000,I32))
    prop,offset,flags=lookup(g,C,obj,atom,missing)
    mask=(C['JS_ASM_PROP_TMASK']|(8 if store else 0))<<C['JS_ASM_SHAPE_PROP_FLAGS_SHIFT']
    g.guard(g.compare('eq',g.binary('and',flags,c(mask,I32)),c(0,I32)),missing)
    if store:
        g.guard(g.compare('ne',g.binary('and',flags,c(2<<C['JS_ASM_SHAPE_PROP_FLAGS_SHIFT'],I32)),c(0,I32)),missing)
    return g.emit('array_property_slot',SLOT,obj,prop,offset,receiver,key,store=store)


def verify(p,b,i,fail,defs):
    from generate import C
    def need(ok,why):
        if not ok:fail(b,'sparse array property slot: '+why)
    store=p.spec.name=='put_array_el'
    need(p.entry_abi=='stack' and (store and p.spec.family=='service_plan' or
         not store and p.spec.family=='indexed' and p.spec.name in ('get_array_el','get_array_el2','get_array_el3')),'undeclared entry')
    need(len(i.args)==5 and i.result.type==SLOT and i.attrs.get('store') is store,'result/operation mismatch')
    obj,prop,offset,receiver,key=i.args
    need(receiver==p.inputs[-1] and key==p.inputs[1 if store else 0],'original receiver/key required')
    def d(v):return None if v.constant else defs[v.id][2]
    def op(v,name):
        x=d(v);need(x is not None and x.op==name,'expected '+name);return x
    def field(v,name,base):
        x=d(v);return bool(x and x.op=='field' and x.attrs['field']==name and x.args==(base,))
    def addr(v,base,index,scale,off=0):
        x=d(v);return bool(x and x.op=='address' and x.args==(base,index) and x.attrs['scale']==scale and x.attrs['offset']==off)
    def true_edge(block,target=b):
        pending=[p.entry];seen=set()
        while pending:
            x=pending.pop()
            if x in seen:continue
            if x is target:return False
            seen.add(x);t=x.terminator
            succ=t.args[1:] if t.op=='branch' else t.args if t.op=='jump' else ()
            pending.extend(y for n,y in enumerate(succ) if x is not block or n!=0)
        return True
    conditions=[]
    for x in p.blocks:
        t=x.terminator
        if t.op=='branch' and true_edge(x):conditions.append((x,d(t.args[0])))
    def comparison(predicate,a,z):
        return any(x and x.op=='compare' and x.attrs['predicate']==predicate and x.args==(a,z) for _,x in conditions)
    pointer=op(obj,'operand_pointer');need(pointer.args==(receiver,) and obj.type==OBJECT,'object root mismatch')
    # Operand tag proofs are also enforced by the owner/dataflow verifier.
    classes=[x.result for block in p.blocks for x in block.instructions if field(x.result,'object.class',obj)]
    need(any(comparison('eq',x,c(C['JS_ASM_CLASS_ARRAY'],I16)) for x in classes),'array class guard required')
    masks=[x.result for block in p.blocks for x in block.instructions if x.op=='and' and
           field(x.args[0],'object.flags',obj) and x.args[1]==c(16,I8)]
    need(any(comparison('eq',x,c(0,I8)) for x in masks),'non-fast-array guard required')
    at=op(prop,'address');need(at.attrs['scale']==C['JS_ASM_SHAPE_PROP_SIZE'] and at.attrs['offset']==0 and at.args[1]==offset,'descriptor index mismatch')
    sub=op(op(offset,'zext').args[0],'sub');index,one=sub.args;need(one==c(1,I32),'one-based hash index required')
    phi=op(index,'phi');need(len(phi.attrs['incoming'])==2,'hash chain phi required')
    pairs=phi.attrs['incoming'];firsts=[(v,x) for v,x in pairs if d(v) and d(v).op=='load'];nexts=[(v,x) for v,x in pairs if d(v) and d(v).op=='and']
    need(len(firsts)==len(nexts)==1,'hash bucket/next inputs required')
    first,entry=firsts[0];next_,collision=nexts[0]
    bucket_addr=op(op(first,'load').args[0],'address');hashbase,bucket= bucket_addr.args
    need(bucket_addr.attrs['scale']==4 and bucket_addr.attrs['offset']==0,'bucket stride mismatch')
    base=op(hashbase,'address');shape=base.args[0]
    need(base.args[1]==c(0) and base.attrs['scale']==1 and base.attrs['offset']==C['JS_ASM_SHAPE_HASH_TABLE'] and
         field(shape,'object.shape',obj),'shape hash root mismatch')
    mask_and=op(op(bucket,'zext').args[0],'and');atom,mask=mask_and.args
    need(field(mask,'shape.mask',shape),'shape mask mismatch')
    count=op(op(at.args[0],'address').args[1],'add')
    need(addr(at.args[0],hashbase,count.result,4) and count.args[1]==c(1) and
         op(count.args[0],'zext').args==(mask,),'descriptor table mismatch')
    integer,tag=op(atom,'or').args
    need(tag==c(0x80000000,I32) and (read:=op(integer,'operand')).args==(key,) and
         read.attrs['kind']=='int' and comparison('sge',integer,c(0,I32)),'nonnegative original integer key required')
    nonempty=[x for x,test in conditions if test and test.op=='compare' and
              test.attrs['predicate']=='ne' and test.args==(index,c(0,I32))]
    metadata=[defs[prop.id][0]]+[block for block in p.blocks for node in block.instructions
             if node.op=='field' and node.attrs['field'] in ('property.atom','property.flags') and node.args==(prop,)]
    need(any(all(true_edge(x,target) for target in metadata) for x in nonempty),
         'nonempty hash chain guard must precede descriptor access')
    matches=[x for x,test in conditions if test and test.op=='compare' and test.attrs['predicate']=='eq' and
             field(test.args[0],'property.atom',prop) and test.args[1]==atom]
    need(len(matches)==1,'matching descriptor atom guard required')
    flags,chain_mask=op(next_,'and').args
    need(field(flags,'property.flags',prop) and chain_mask==c(C['JS_ASM_SHAPE_PROP_NEXT_MASK'],I32) and
         matches[0].terminator.args[2] is collision and collision.terminator.op=='jump' and
         collision.terminator.args==(defs[index.id][0],) and entry.terminator.op=='jump' and
         entry.terminator.args==(defs[index.id][0],),'hash chain recurrence mismatch')
    required=(C['JS_ASM_PROP_TMASK']|(8 if store else 0))<<C['JS_ASM_SHAPE_PROP_FLAGS_SHIFT']
    ordinary=[x.result for block in p.blocks for x in block.instructions if x.op=='and' and x.args==(flags,c(required,I32))]
    need(any(comparison('eq',x,c(0,I32)) for x in ordinary),'ordinary data descriptor guard required')
    if store:
        writable=[x.result for block in p.blocks for x in block.instructions if x.op=='and' and x.args==(flags,c(2<<C['JS_ASM_SHAPE_PROP_FLAGS_SHIFT'],I32))]
        need(any(comparison('ne',x,c(0,I32)) for x in writable),'writable descriptor guard required')


def verify_load(p,b,pointer,fail,defs):
    if p.spec.family!='indexed':return
    seen=set()
    def raw(v,derived=False):
        if v.constant:return False
        if v.id in seen:return True
        seen.add(v.id);x=defs[v.id][2]
        if x.op=='array_property_slot':return derived
        if x.op=='address':return raw(x.args[0],True)
        return x.op=='field' and x.attrs['field']=='object.values'
    if raw(pointer):fail(b,'indexed descriptor values require a checked sparse property slot')
