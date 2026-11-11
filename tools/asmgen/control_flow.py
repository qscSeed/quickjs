"""Shared branch, ToBoolean and tag-predicate semantics.

Branch offsets remain relative to the operand's address. Polling, VM-register
updates and C calls are explicit backend boundaries, not per-opcode calls.
"""
from operations import Operation
from ir import Builder, I1, I8, I32, I64, F64, OBJECT, BYTES, c


def control_operations():
    result=[Operation(name,'flow',1,push_count=0,decoder=kind,service='truthy')
            for name,kind in [('if_true','i32'),('if_false','i32'),('if_true8','i8'),('if_false8','i8')]]
    result += [Operation(name,'flow',0,push_count=0,decoder=kind)
               for name,kind in [('goto','i32'),('goto16','i16'),('goto8','i8')]]
    result += [Operation('lnot','logical',1,service='truthy')]
    result += [Operation(name,'predicate',1,service='typeof_object' if name=='typeof_is_function' else None)
               for name in ('is_undefined_or_null','is_undefined','is_null','typeof_is_undefined','typeof_is_function')]
    return result


def truthiness(g,operand,slow):
    done=g.block('boolean_ready')
    incoming=[]
    def accept(value):
        incoming.append((value,g.current));g.jump(done)
    cases=[({0,1},'integer'),({2,3},'nullish'),({8},'floating'),
           ({-1},'object'),({-7,-6},'string'),({7},'short_bigint'),({-8},'symbol')]
    for n,(tags,name) in enumerate(cases):
        yes=g.block('boolean_'+name)
        no=slow if n==len(cases)-1 else g.block('boolean_next')
        g.branch(g.tag_in(operand,tags),yes,no)
        g.at(yes)
        if name=='integer':value=g.compare('ne',g.read(operand,'small_int'),c(0,I32))
        elif name=='nullish':value=c(False,I1)
        elif name=='floating':value=g.compare('one',g.read(operand,'float'),c(0,F64))
        elif name=='object':
            flags=g.load_field('object.htmldda',g.pointer(operand,OBJECT))
            value=g.compare('eq',g.binary('and',flags,c(1,I8)),c(0,I8))
        elif name=='string':
            length=g.load_field('string.length',g.pointer(operand,BYTES))
            value=g.compare('ne',g.binary('and',length,c(0x7fffffff,I32)),c(0,I32))
        elif name=='short_bigint':value=g.compare('ne',g.read(operand,'bits'),c(0))
        else:value=c(True,I1)
        accept(value)
        if no!=slow:g.at(no)
    g.at(done)
    return g.merge(I1,incoming)


def describe_control(spec,from_service=False,complex_entry=False):
    g=Builder(spec,entry_abi='int_result' if from_service else 'truthy_complex' if complex_entry else 'stack')
    primitive_entry=not from_service and not complex_entry and spec.service=='truthy'
    def ordinary_condition():
        slow=g.block('complex_truthiness' if primitive_entry else 'slow')
        if primitive_entry:
            g.guard(g.tag_in(g.inputs[0],{0,1}),slow)
            value=g.compare('ne',g.read(g.inputs[0],'small_int'),c(0,I32))
        else:value=truthiness(g,g.inputs[0],slow)
        return value,slow
    def slow_end(slow):
        g.at(slow).end('truthy_continue' if primitive_entry else 'slow')
    if spec.family=='flow':
        if spec.pop:
            if from_service:
                condition=g.compare('ne',g.emit('runtime_result',I32),c(0,I32))
            else:
                condition,slow=ordinary_condition()
        if spec.pop:
            take=condition if spec.name.startswith('if_true') else g.binary('xor',condition,c(True,I1))
            taken,fallthrough=g.block('branch_taken'),g.block('branch_fallthrough')
            # A bytecode branch is control flow, not a data-dependent PC
            # select. Distinct audited exits also preserve branch history for
            # the threaded interpreter's indirect dispatch predictor.
            g.branch(take,taken,fallthrough)
            g.at(taken).end('flow',g.emit('branch_offset',I64,kind=spec.decoder))
            g.at(fallthrough).end('flow',c(spec.pc_advance))
        else:g.end('flow',g.emit('branch_offset',I64,kind=spec.decoder))
        if spec.pop and not from_service:slow_end(slow)
    elif spec.family=='logical':
        if from_service:condition=g.compare('ne',g.emit('runtime_result',I32),c(0,I32))
        else:
            condition,slow=ordinary_condition()
        g.finish(g.binary('xor',condition,c(True,I1)))
        if not from_service:slow_end(slow)
    else:
        operand=g.inputs[0]
        if spec.name in ('is_undefined_or_null','is_undefined','is_null'):
            tags={'is_undefined_or_null':{2,3},'is_undefined':{3},'is_null':{2}}[spec.name]
            g.finish(g.tag_in(operand,tags))
        elif spec.name=='typeof_is_undefined':
            obj,primitive=g.block('object'),g.block('primitive')
            g.branch(g.tag_in(operand,{-1}),obj,primitive)
            g.at(obj)
            flags=g.load_field('object.htmldda',g.pointer(operand,OBJECT))
            g.finish(g.compare('ne',g.binary('and',flags,c(1,I8)),c(0,I8)))
            g.at(primitive).finish(g.tag_in(operand,{3}))
        elif from_service:
            atom=g.emit('named_atom',I32,name='function')
            g.finish(g.compare('eq',g.emit('runtime_result',I32),atom))
        else:
            obj,primitive=g.block('object'),g.block('primitive')
            g.branch(g.tag_in(operand,{-1}),obj,primitive)
            g.at(obj).slow()
            g.at(primitive).finish(c(False,I1))
    return g.build()
