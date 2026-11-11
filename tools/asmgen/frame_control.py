"""Checked frame ownership, exception markers and frame-return entry semantics."""
from operations import Operation
from ir import Builder, FrameRoot, JSValue, TupleType, I32, I64, BYTECODE, c


def frame_control_operations():
    result=[Operation(name,'checked_producer',0,bank=bank,decoder='u16',service=service)
            for name,bank,service in [('get_loc_check','locals','tdz'),('get_loc_checkthis','locals','tdz_this'),
                                      ('get_var_ref_check','var_refs','tdz')]]
    result += [Operation(name,'checked_store',1,keep=keep,bank=bank,decoder='u16',service=service)
               for name,keep,bank,service in [('put_loc_check',False,'locals','tdz'),
                   ('set_loc_check',True,'locals','tdz'),('put_loc_check_init',False,'locals','init_error'),
                   ('put_var_ref_check',False,'var_refs','tdz'),('put_var_ref_check_init',False,'var_refs','init_error')]]
    result += [Operation('set_loc_uninitialized','clear_frame',0,push_count=0,bank='locals',decoder='u16')]
    result += [Operation('catch','marker',0,decoder='i32'),
               Operation('gosub','marker',0,decoder='i32',push_count=0,transient_push=1)]
    result += [Operation('ret','ret',1,push_count=0)]
    result += [Operation('return','return',1,push_count=0),Operation('return_undef','return',0,push_count=0)]
    return result


def describe_frame_control(spec):
    g=Builder(spec)
    if spec.family in ('checked_producer','checked_store','clear_frame'):
        index=g.decode('u16')
        slot=g.frame_slot(spec.bank,g.cast('zext',index,I64))
        if spec.family=='clear_frame':
            g.write_frame(slot,g.immediate(c(0),4))
        else:
            old=g.load_value(slot,FrameRoot(spec.bank))
            slow=g.block('uninitialized' if spec.service!='init_error' else 'already_initialized')
            g.guard(g.compare('eq' if spec.service=='init_error' else 'ne',old.tag,c(4)),slow)
            if spec.family=='checked_producer':g.finish(g.retain(old))
            else:
                value=g.retain(g.operand_value(g.inputs[0])) if spec.keep else g.move_operand(g.inputs[0])
                g.write_frame(slot,value)
            g.at(slow).end('slow',index)
    elif spec.family=='return':
        value=g.move_operand(g.inputs[0]) if spec.pop else g.immediate(c(0),3)
        g.end('return',value)
    elif spec.family=='marker':
        pair=g.emit('label_position',TupleType((I32,I64)))
        displacement=g.emit('extract',I32,pair,index=0)
        after=g.emit('extract',I64,pair,index=1)
        bytecode=g.emit('state_field',BYTECODE,field='bytecode')
        base=g.cast('ptrtoint',g.load_field('bytecode.code',bytecode),I64)
        if spec.name=='catch':
            target=g.binary('add',g.binary('sub',after,c(4)),g.cast('sext',displacement,I64))
            marker=g.cast('trunc',g.binary('sub',target,base),I32)
            g.finish(g.immediate(marker,5))
        else:
            marker=g.cast('trunc',g.binary('sub',after,base),I32)
            target=g.binary('add',g.binary('sub',after,c(4)),g.cast('sext',displacement,I64))
            g.end('push_jump',g.immediate(marker,0),target)
    else:
        slow=g.block('bad_return')
        g.guard(g.tag_in(g.inputs[0],{0}),slow)
        index=g.read(g.inputs[0],'int')
        bytecode=g.emit('state_field',BYTECODE,field='bytecode')
        g.guard(g.compare('ult',index,g.load_field('bytecode.length',bytecode)),slow)
        base=g.cast('ptrtoint',g.load_field('bytecode.code',bytecode),I64)
        target=g.binary('add',base,g.cast('zext',index,I64))
        g.end('return_to_pc',target)
        g.at(slow).slow()
    return g.build()
