"""Bytecode semantics: no LLVM text, SSA names, physical registers or cache mode."""
from dataclasses import dataclass
from ir import Builder, InputEffect, JSValue, I1, I8, I16, I32, I64, F32, F64, OBJECT, PROPERTY, SLOT, BYTES, FrameRoot, DECODERS, c


# The opcode registry marks only final executable encodings with IC(...).
def has_feedback(name):
    return name in FEEDBACK_OPCODES

import re
from pathlib import Path
FEEDBACK_OPCODES=frozenset(re.findall(r'^IC\(\s*(\w+),',
    (Path(__file__).resolve().parents[2]/'quickjs-opcode.h').read_text(),re.M))

@dataclass(frozen=True)
class Operation:
    name: str
    family: str
    pop: int = 2
    keep: bool = False
    length: bool = False
    bank: str | None = None
    decoder: str | None = None
    fixed_index: int | None = None
    literal: int = 0
    tag: int = 0
    push_count: int | None = None
    stack_map: tuple = ()
    service: str | None = None
    transient_push: int = 0

    @property
    def push(self):
        if self.push_count is not None:return self.push_count
        return int(self.keep) if self.family in ('store','checked_store') else 1+int(self.keep)

    @property
    def physical_push(self):return self.push+self.transient_push

    @property
    def pc_advance(self):
        size=DECODERS[self.decoder][1] if self.decoder else 4 if self.family=='field' and not self.length else 0
        return size + (4 if self.family!='native' and has_feedback(self.name) else 0)


    @property
    def input_effects(self):
        if self.family=='fusion':return (InputEffect.KEEP,)
        if self.family=='native':return ()
        if self.family=='reference':return (InputEffect.RELEASE,)*self.pop
        if self.family=='local_numeric':return (InputEffect.DISCARD_NUMBER,)*self.pop
        if self.family=='protocol':return (InputEffect.SERVICE,)*self.pop
        if self.family=='error':return ()
        if self.family=='environment':return ()
        if self.family in ('post','constructor_result'):return (InputEffect.KEEP,)
        if self.family=='constructor_guard':return ()
        if self.family=='throw':return (InputEffect.TRANSFER,)
        if self.family=='binding':return (InputEffect.TRANSFER,)*self.pop
        if self.family=='invocation':return (InputEffect.KEEP,)*self.pop
        if self.family=='service_plan':
            from service_plans import effects
            return effects(self)
        if self.family in ('runtime_guard','suspend'):return (InputEffect.KEEP,)*self.pop
        if self.family=='runtime_stack':return (InputEffect.SERVICE,)*self.pop
        if self.family in ('runtime','sentinel'):return ()
        if self.family in ('checked_producer','clear_frame','marker'):return ()
        if self.family=='return':return (InputEffect.TRANSFER,)*self.pop
        if self.family=='ret':return (InputEffect.DISCARD_NUMBER,)
        if self.family in ('flow','logical','predicate'):return (InputEffect.RELEASE,)*self.pop
        if self.family=='shuffle':
            return tuple(InputEffect.TRANSFER if i in self.stack_map else InputEffect.RELEASE for i in range(self.pop))
        if self.family=='producer':return ()
        if self.family in ('store','checked_store'):return (InputEffect.KEEP if self.keep else InputEffect.TRANSFER,)
        if self.family=='indexed' and self.name=='get_array_el3':return (InputEffect.KEEP,InputEffect.KEEP)
        if self.family=='indexed':
            return (InputEffect.DISCARD_NUMBER,InputEffect.KEEP if self.keep else InputEffect.RELEASE)
        if self.family=='numeric':
            return (InputEffect.DISCARD_NUMBER,)*self.pop
        return (InputEffect.KEEP if self.keep else InputEffect.RELEASE,)

    @property
    def ownership(self):
        if self.family=='reference':return 'compare_rooted_operands; release_left_then_right; preserve_boolean_across_C_destruction'
        if self.family in ('post','constructor_result'):return 'preserve_original_stack_owner_and_push_numeric_result'
        if self.family=='constructor_guard':return 'preserve_hidden_cached_top_across_no_op_guard; materialize_only_for_C_error'
        if self.family=='throw':return 'pop_then_transfer_exception_owner_to_existing_throw_service'
        if self.family=='service_plan':return 'explicit_C_consumes; ordered_IR_release_continuations; prefix_owners_preserved'
        if self.family=='invocation':return 'borrow_rooted_function_receiver_arguments; transfer_to_existing_frame_protocol'
        if self.family=='runtime':return 'C_result_owner_checked_and_transferred_once'
        if self.family=='runtime_stack':return 'existing_semantic_stack_API_owns_operand_replacement; IR_commits_VM_SP'
        if self.family=='runtime_guard':return 'guard_borrowed_owner_without_copying'
        if self.family=='suspend':return 'defer_operand_stack_effect_to_existing_generator_continuation'
        if self.family=='sentinel':return 'internal_immediate_marker_without_reference_owner'
        if self.family=='checked_producer':return 'guard_initialized_frame_borrow_then_retain_or_raise'
        if self.family=='checked_store':return 'guard_frame_initialization_then_install_input_and_release_old_owner'
        if self.family=='clear_frame':return 'install_uninitialized_before_releasing_old_frame_owner'
        if self.family=='return':return 'transfer_result_owner_to_frame_continuation'
        if self.family in ('marker','ret'):return 'internal_integer_code_offsets; no reference owners created'
        if self.family=='flow':return 'consume_condition_before_poll; preserve_register_top_on_unconditional_branch'
        if self.family in ('logical','predicate'):return 'classify_borrowed_value_then_release_original_owner'
        if self.family=='shuffle':return 'move_each_surviving_input_once; retain_duplicates; release_removed_inputs_before_commit'
        if self.family=='producer':return 'retain_frame_borrow_or_push_immediate; preserve_prior_cached_owner'
        if self.family=='store':return 'install_transferred_or_retained_input_then_release_old_frame_owner'
        if self.family=='indexed':return 'retain_element_before_releasing_receiver; consume_guarded_integer_key'
        return 'retain_result_then_release_receiver' if self.family == 'field' else 'replace_guarded_numbers'


def operations():
    from control_flow import control_operations
    from frame_control import frame_control_operations
    from runtime_ir import runtime_operations
    from service_plans import plan_operations
    from invocation import invocation_operations
    from bindings_ir import binding_operations
    from simple_control import simple_operations
    from environment_ir import environment_operations
    from error_ir import error_operations
    from protocol_ops import protocol_operations
    from local_numeric import local_operations
    binary = ('add','sub','mul','div','mod','pow','and','or','xor','shl','sar','shr',
              'lt','lte','gt','gte','eq','neq','strict_eq','strict_neq')
    return [Operation(n,'numeric') for n in binary] + [
        Operation(n,'numeric',1) for n in ('neg','not','inc','dec','plus')] + [
        Operation('get_field','field',1), Operation('get_field2','field',1,keep=True),
        Operation('get_length','field',1,length=True),
        Operation('get_array_el','indexed'),Operation('get_array_el2','indexed',keep=True),Operation('get_array_el3','indexed',keep=True,push_count=3)] + producers() + stores() + shuffles() + control_operations() + frame_control_operations() + runtime_operations() + plan_operations() + invocation_operations() + binding_operations() + simple_operations() + environment_operations() + error_operations() + protocol_operations() + local_operations()


def shuffles():
    # Outputs are bottom-to-top; input slot zero denotes the original top.
    # The map is the single ownership/layout definition for both storage modes.
    shapes = {
        'nop': (0,()), 'drop': (1,()), 'nip': (2,(0,)), 'nip1': (3,(1,0)),
        'dup': (1,(0,0)), 'dup1': (2,(1,1,0)), 'dup2': (2,(1,0,1,0)),
        'dup3': (3,(2,1,0,2,1,0)), 'insert2': (2,(0,1,0)),
        'insert3': (3,(0,2,1,0)), 'insert4': (4,(0,3,2,1,0)),
        'perm3': (3,(1,2,0)), 'perm4': (4,(1,3,2,0)), 'perm5': (5,(1,4,3,2,0)),
        'swap': (2,(0,1)), 'swap2': (4,(1,0,3,2)),
        'rot3l': (3,(1,0,2)), 'rot3r': (3,(0,2,1)),
        'rot4l': (4,(2,1,0,3)), 'rot5l': (5,(3,2,1,0,4)),
    }
    return [Operation(name,'shuffle',pop,push_count=len(mapping),stack_map=mapping)
            for name,(pop,mapping) in shapes.items()]


def shuffle(spec):
    g=Builder(spec)
    seen=set()
    values=[]
    for slot in spec.stack_map:
        operand=g.inputs[slot]
        values.append(g.retain(g.operand_value(operand)) if slot in seen else g.move_operand(operand))
        seen.add(slot)
    g.end('stack_commit',*values)
    return g.build()


def producers():
    specs=[Operation('push_'+str(i) if i>=0 else 'push_minus1','producer',0,literal=i)
           for i in range(-1,8)]
    specs += [Operation(name,'producer',0,literal=value,tag=tag) for name,value,tag in
              [('undefined',0,3),('null',0,2),('push_false',0,1),('push_true',1,1)]]
    specs += [Operation('push_'+kind,'producer',0,decoder=kind) for kind in ('i8','i16','i32')]
    specs.append(Operation('push_bigint_i32','producer',0,decoder='i32',tag=7))
    for base,bank,small in [('get_loc','locals',True),('get_arg','args',False),('get_var_ref','var_refs',False),('push_const','constants',True)]:
        specs.append(Operation(base,'producer',0,bank=bank,decoder='u32' if bank=='constants' else 'u16'))
        if small:specs.append(Operation(base+'8','producer',0,bank=bank,decoder='u8'))
        if bank!='constants':specs += [Operation(base+str(i),'producer',0,bank=bank,fixed_index=i) for i in range(4)]
    return specs


def produce(spec):
    g=Builder(spec)
    decoded=g.decode(spec.decoder) if spec.decoder else None
    if spec.bank:
        index=g.cast('zext',decoded,I64) if decoded else c(spec.fixed_index)
        pointer=g.frame_slot(spec.bank,index)
        g.finish(g.retain(g.load_value(pointer,FrameRoot(spec.bank))))
    else:
        value=decoded if decoded else c(spec.literal,I32)
        if spec.tag==7:value=g.cast('sext',value,I64)
        g.finish(g.immediate(value,spec.tag))
    return g.build()


def stores():
    specs=[]
    for bank,stem,small in [('locals','loc',True),('args','arg',False),('var_refs','var_ref',False)]:
        for verb,keep in [('put',False),('set',True)]:
            base=verb+'_'+stem
            specs.append(Operation(base,'store',1,keep=keep,bank=bank,decoder='u16'))
            if small:specs.append(Operation(base+'8','store',1,keep=keep,bank=bank,decoder='u8'))
            specs += [Operation(base+str(i),'store',1,keep=keep,bank=bank,fixed_index=i) for i in range(4)]
    return specs


def store(spec):
    g=Builder(spec)
    index=g.cast('zext',g.decode(spec.decoder),I64) if spec.decoder else c(spec.fixed_index)
    pointer=g.frame_slot(spec.bank,index)
    value=g.retain(g.operand_value(g.inputs[0])) if spec.keep else g.move_operand(g.inputs[0])
    g.write_frame(pointer,value)
    return g.build()


COMPARISONS = {'lt':('slt','olt'),'lte':('sle','ole'),'gt':('sgt','ogt'),
               'gte':('sge','oge'),'eq':('eq','oeq'),'neq':('ne','une'),
               'strict_eq':('eq','oeq'),'strict_neq':('ne','une')}


def both_integers(g,a,b):
    return g.binary('and',g.tag_in(a,{0}),g.tag_in(b,{0}))


def as_number(g,operand,slow):
    """Structured conditional expression; creates its own checked merge value."""
    integer, check_float, floating, done = [g.block(n) for n in
        ('integer_number','check_float','floating_number','number_ready')]
    g.branch(g.tag_in(operand,{0}),integer,check_float,likely=False)
    g.at(integer)
    iv=g.cast('sitofp',g.read(operand,'int'),F64)
    g.jump(done)
    g.at(check_float)
    g.branch(g.tag_in(operand,{8}),floating,slow,likely=True)
    g.at(floating)
    fv=g.read(operand,'float')
    g.jump(done)
    g.at(done)
    return g.merge(F64,[(iv,integer),(fv,floating)])


def numeric(spec):
    g=Builder(spec)
    if spec.pop==1:
        return unary(g)
    if spec.name in ('mod','pow','and','or','xor','shl','sar','shr'):
        return integers(g)
    name=spec.name
    b,a=g.inputs
    integer, floating, slow = [g.block(n) for n in ('integers','numbers','slow')]
    g.branch(both_integers(g,a,b),integer,floating)
    g.at(integer)
    av,bv=g.read(a,'int'),g.read(b,'int')
    if name in ('add','sub','mul'):
        value,overflow=g.checked(name,av,bv)
        bad=overflow
        if name=='mul':
            zero=g.compare('eq',value,c(0,I32))
            negative=g.compare('slt',g.binary('or',av,bv),c(0,I32))
            bad=g.binary('or',overflow,g.binary('and',zero,negative))
        g.guard(g.compare('eq',bad,c(False,I1)),floating)
        g.finish(value)
    elif name=='div':
        # sdiv/srem are only emitted after guarding LLVM's poison cases.
        zero_divisor=g.compare('eq',bv,c(0,I32))
        overflow=g.binary('and',g.compare('eq',av,c(-2147483648,I32)),g.compare('eq',bv,c(-1,I32)))
        negative_zero=g.binary('and',g.compare('eq',av,c(0,I32)),g.compare('slt',bv,c(0,I32)))
        bad=g.binary('or',zero_divisor,g.binary('or',overflow,negative_zero))
        g.guard(g.compare('eq',bad,c(False,I1)),floating)
        quotient=g.binary('sdiv',av,bv)
        remainder=g.binary('srem',av,bv)
        g.guard(g.compare('eq',remainder,c(0,I32)),floating)
        g.finish(quotient)
    else:
        g.finish(g.compare(COMPARISONS[name][0],av,bv))
    g.at(floating)
    af,bf=as_number(g,a,slow),as_number(g,b,slow)
    g.finish(g.compare(COMPARISONS[name][1],af,bf) if name in COMPARISONS else g.binary('f'+name,af,bf))
    g.at(slow).slow()
    return g.build()


def integers(g):
    name=g.spec.name
    b,a=g.inputs
    slow=g.block('slow')
    g.guard(both_integers(g,a,b),slow)
    av,bv=g.read(a,'int'),g.read(b,'int')
    if name in ('and','or','xor'):
        g.finish(g.binary(name,av,bv))
    elif name in ('shl','sar','shr'):
        shift=g.binary('and',bv,c(31,I32))  # LLVM shifts must not receive >=32.
        value=g.binary({'shl':'shl','sar':'ashr','shr':'lshr'}[name],av,shift)
        if name=='shr':
            unsigned, signed = g.block('unsigned_result'),g.block('integer_result')
            g.branch(g.compare('slt',value,c(0,I32)),unsigned,signed)
            g.at(unsigned).finish(g.cast('uitofp',value,F64))
            g.at(signed).finish(value)
        else:
            g.finish(value)
    elif name=='mod':
        positive=g.binary('and',g.compare('sge',av,c(0,I32)),g.compare('sgt',bv,c(0,I32)))
        g.guard(positive,slow)
        g.finish(g.binary('srem',av,bv))
    else:
        g.guard(g.compare('eq',bv,c(0,I32)),slow)
        g.finish(c(1,I32))
    g.at(slow).slow()
    return g.build()


def unary(g):
    name=g.spec.name
    top=g.inputs[0]
    slow=g.block('slow')
    if name=='neg':
        floating, small = g.block('float'),g.block('small_number')
        g.branch(g.tag_in(top,{8}),floating,small)
        g.at(floating).finish(g.cast('fneg',g.read(top,'float'),F64))
        g.at(small)
        g.guard(g.tag_in(top,{0,1,2}),slow)
        iv=g.read(top,'small_int')
        exceptional=g.binary('or',g.compare('eq',iv,c(0,I32)),g.compare('eq',iv,c(-2147483648,I32)))
        as_float, as_int=g.block('negative_zero_or_overflow'),g.block('integer_result')
        g.branch(exceptional,as_float,as_int)
        g.at(as_float).finish(g.cast('fneg',g.cast('sitofp',iv,F64),F64))
        g.at(as_int).finish(g.binary('sub',c(0,I32),iv))
    elif name=='plus':
        g.guard(g.tag_in(top,{0,1,2,8}),slow)
        tag=g.choose(g.tag_in(top,{8}),c(8),c(0))
        g.finish(g.immediate(g.read(top,'bits'),tag))
    else:
        g.guard(g.tag_in(top,{0}),slow)
        iv=g.read(top,'int')
        if name=='not':
            g.finish(g.binary('xor',iv,c(-1,I32)))
        else:
            result,overflow=g.checked('add' if name=='inc' else 'sub',iv,c(1,I32))
            g.guard(g.compare('eq',overflow,c(False,I1)),slow)
            g.finish(result)
    g.at(slow).slow()
    return g.build()


def field_read(spec, constants, length_atom,extended_entry=False):
    if not extended_entry:
        from feedback_ir import field_entry
        return field_entry(spec,constants)
    g=Builder(spec,entry_abi='field_extended' if extended_entry else 'stack')
    if extended_entry:g.phase='extended'
    receiver=g.inputs[0]
    object_entry=g.block('object_entry')
    primitive=g.block('primitive')
    slow=g.block('slow') if extended_entry or spec.length else None
    loop, lookup, candidate, collision, found, value = [g.block(n) for n in
        ('prototype_loop','hash_chain','candidate','collision','found','value')]
    missing, prototype, absent = [g.block(n) for n in ('missing','prototype','absent')]
    string_length=g.block('string_length') if extended_entry or spec.length else None
    # The atom is an explicit input node, resolved from bytecode by the bridge.
    atom=g.emit('field_atom' if extended_entry else 'atom',I32)
    incoming=[]
    g.branch(g.tag_in(receiver,{-1}),object_entry,primitive)
    g.at(object_entry)
    receiver_obj=g.pointer(receiver,OBJECT)
    incoming.append((receiver_obj,g.current));g.jump(loop)
    g.at(loop)
    obj=g.merge(OBJECT,incoming)
    shape=g.load_field('object.shape',obj)
    mask=g.load_field('shape.mask',shape)
    bucket=g.cast('zext',g.binary('and',atom,mask),I64)
    hashbase=g.address(shape,c(0),offset=constants['JS_ASM_SHAPE_HASH_TABLE'])
    first_index=g.load(g.address(hashbase,bucket,scale=4),I32)
    count=g.binary('add',g.cast('zext',mask,I64),c(1))
    properties=g.address(hashbase,count,scale=4,kind=PROPERTY)
    g.jump(lookup)
    g.at(lookup)
    index=g.merge(I32,[(first_index,loop)])
    g.branch(g.compare('eq',index,c(0,I32)),missing,candidate)
    g.at(candidate)
    idx=g.cast('zext',g.binary('sub',index,c(1,I32)),I64)
    prop=g.address(properties,idx,scale=constants['JS_ASM_SHAPE_PROP_SIZE'],kind=PROPERTY)
    key=g.load_field('property.atom',prop)
    flags=g.load_field('property.flags',prop)
    g.branch(g.compare('eq',key,atom),found,collision)
    g.at(collision)
    next_index=g.binary('and',flags,c(constants['JS_ASM_SHAPE_PROP_NEXT_MASK'],I32))
    g.jump(lookup)
    g.add_incoming(index,next_index,collision)
    g.at(found)
    special=constants['JS_ASM_PROP_TMASK'] << constants['JS_ASM_SHAPE_PROP_FLAGS_SHIFT']
    ordinary=g.compare('eq',g.binary('and',flags,c(special,I32)),c(0,I32))
    accessor=g.block('accessor')
    g.branch(ordinary,value,accessor)
    g.at(accessor)
    # Only get_length has a specialized intrinsic here. Other descriptor
    # kinds are classified in a separate IR region, so LLVM cannot merge
    # their getter tests into the ordinary data-property fast path.
    if spec.length:
        getset=constants['JS_ASM_PROP_GETSET'] << constants['JS_ASM_SHAPE_PROP_FLAGS_SHIFT']
        g.guard(g.compare('eq',g.binary('and',flags,c(special,I32)),c(getset,I32)),slow)
    slots=g.load_field('object.values',obj)
    slot=g.address(slots,idx,scale=constants['JS_ASM_VALUE_SIZE'],kind=SLOT)
    if spec.length:
        from field_getters import typed_array_length
        generic_getter=g.block('generic_length_getter')
        typed_array_length(g,constants,receiver,slot,generic_getter)
        g.at(generic_getter)
    g.end('field_accessor',flags,slot)
    g.at(value)
    values=g.load_field('object.values',obj)
    slot=g.address(values,idx,scale=constants['JS_ASM_VALUE_SIZE'],kind=SLOT)
    result=g.load_value(slot,receiver)
    if extended_entry and not spec.length:
        # Object chains are rooted by the receiver; primitive chains by the
        # executing function's realm. Both roots stay live until the retain.
        result=JSValue(result.payload,result.tag,'borrowed',
                       dependencies=result.dependencies|frozenset([FrameRoot('realm').owner]))
    g.finish(g.retain(result))  # Retain precedes the terminal receiver release.
    g.at(missing)
    object_flags=g.load_field('object.flags',obj)
    exotic=g.binary('and',object_flags,c(constants['JS_ASM_OBJECT_EXOTIC'],I8))
    if not spec.length and extended_entry:
        array_miss=g.block('fast_array_nonindex_miss')
        g.branch(g.compare('ne',exotic,c(0,I8)),array_miss,prototype)
        g.at(array_miss)
        g.guard(g.compare('ne',g.binary('and',object_flags,c(16,I8)),c(0,I8)),slow)
        g.guard(g.compare('eq',g.load_field('object.class',obj),c(constants['JS_ASM_CLASS_ARRAY'],I16)),slow)
        g.guard(g.compare('eq',g.binary('and',atom,c(0x80000000,I32)),c(0,I32)),slow)
        g.jump(prototype)
    elif not spec.length:
        extended=g.block('extended_exotic_lookup')
        g.branch(g.compare('ne',exotic,c(0,I8)),extended,prototype)
        g.at(extended).end('field_extended',atom)
    else:
        # Named length cannot be an integer-index exotic property. Typed
        # arrays therefore continue the ordinary descriptor/prototype lookup.
        exotic_length=g.block('typed_array_length_lookup')
        g.branch(g.compare('ne',exotic,c(0,I8)),exotic_length,prototype)
        g.at(exotic_length)
        cls=g.load_field('object.class',obj)
        g.guard(g.binary('and',g.compare('uge',cls,c(constants['JS_ASM_CLASS_UINT8C_ARRAY'],I16)),
                        g.compare('ule',cls,c(constants['JS_ASM_CLASS_FLOAT64_ARRAY'],I16))),slow)
        g.jump(prototype)
    g.at(prototype)
    proto=g.load_field('shape.prototype',shape)
    g.branch(g.compare('eq',proto,c(0,OBJECT)),absent,loop)
    g.add_incoming(obj,proto,prototype)
    g.at(absent).finish(g.immediate(c(0),3))
    g.at(primitive)
    if not extended_entry and not spec.length:
        g.end('field_extended',atom)
    else:
        string=g.tag_in(receiver,{-7,-6})
        length=g.compare('eq',atom,c(length_atom,I32))
        if not spec.length:
            string_property,string_check=g.block('string_nonlength_property'),g.block('string_length_check')
            g.branch(string,string_check,slow)
            g.at(string_check);g.branch(length,string_length,string_property)
            g.at(string_property)
            # Integer atoms may denote own string characters and must use C.
            g.guard(g.compare('eq',g.binary('and',atom,c(0x80000000,I32)),c(0,I32)),slow)
            proto_slot=g.realm_string_prototype()
            prototype_value=g.load_value(proto_slot,FrameRoot('realm'))
            g.guard(g.compare('eq',prototype_value.tag,c(-1)),slow)
            first_proto=g.cast('inttoptr',prototype_value.payload,OBJECT)
            g.guard(g.compare('ne',first_proto,c(0,OBJECT)),slow)
            string_ready=g.current;g.jump(loop);g.add_incoming(obj,first_proto,string_ready)
        else:
            g.branch(g.binary('and',string,length),string_length,slow)
        g.at(string_length)
        ptr=g.pointer(receiver,BYTES)
        raw=g.load_field('string.length',ptr)
        g.finish(g.binary('and',raw,c(0x7fffffff,I32)))
    if slow is not None:g.at(slow).slow()
    return g.build()


def describe(spec, constants, length_atom,from_service=False):
    if spec.family=='local_numeric':
        from local_numeric import describe_local
        return describe_local(spec)
    if spec.family=='protocol':
        from protocol_ops import describe_protocol
        return describe_protocol(spec,constants).verify()
    if spec.family=='error':
        from error_ir import describe_error
        return describe_error(spec)
    if spec.family=='environment':
        from environment_ir import describe_environment
        return describe_environment(spec)
    if spec.family in ('post','constructor_result','constructor_guard','throw'):
        from simple_control import describe_simple
        return describe_simple(spec)
    if spec.family=='binding':
        from bindings_ir import describe_binding
        return describe_binding(spec)
    if spec.family=='invocation':
        from invocation import describe_invocation
        return describe_invocation(spec, constants)
    if spec.family=='service_plan':
        from service_plans import describe_plan
        return describe_plan(spec,from_service,constants=constants)
    if spec.family in ('runtime','runtime_guard','runtime_stack','sentinel','suspend'):
        from runtime_ir import describe_runtime
        return describe_runtime(spec,from_service)
    if spec.family in ('checked_producer','checked_store','clear_frame','marker','return','ret'):
        from frame_control import describe_frame_control
        return describe_frame_control(spec)
    if spec.family in ('flow','logical','predicate'):
        from control_flow import describe_control
        return describe_control(spec,from_service)
    if spec.family=='shuffle':return shuffle(spec)
    if spec.family=='producer':return produce(spec)
    if spec.family=='store':return store(spec)
    if spec.family=='indexed':return indexed_read(spec,constants)
    return numeric(spec) if spec.family=='numeric' else field_read(spec,constants,length_atom)


def indexed_read(spec, constants):
    """Borrow the receiver/key, retain an element before replacing its owners.

    Only the existing numeric typed-array cases are native. BigInt/Float16,
    out-of-bounds, detached buffers and generic keys use the property service.
    """
    g=Builder(spec)
    g.emit('feedback_index',I32)
    key,receiver=g.inputs
    slow,dense,typed=g.block('slow'),g.block('dense_array'),g.block('typed_array')
    keyed_entry=g.block('keyed_ic')
    g.guard(g.binary('and',g.tag_in(receiver,{-1}),g.tag_in(key,{0})),keyed_entry)
    obj=g.pointer(receiver,OBJECT)
    index=g.read(key,'int')
    class_id=g.load_field('object.class',obj)
    array=g.compare('eq',class_id,c(constants['JS_ASM_CLASS_ARRAY'],I16))
    g.branch(array,dense,typed)
    g.at(dense)
    present,sparse=g.block('dense_element'),g.block('sparse_array')
    g.branch(g.compare('ult',index,g.load_field('array.count',obj)),present,sparse)
    g.at(sparse)
    from own_property import sparse_slot
    slot=sparse_slot(g,constants,obj,key,receiver,slow)
    g.finish(g.retain(g.load_value(slot,receiver)))
    g.at(present)
    values=g.load_field('array.values',obj)
    wide_index=g.cast('zext',index,I64)
    slot=g.address(values,wide_index,scale=constants['JS_ASM_VALUE_SIZE'],kind=SLOT)
    g.finish(g.retain(g.load_value(slot,receiver)))
    g.at(typed)
    # Ordinary/exotic object unions are not array metadata: no data pointer is
    # dereferenced until a supported class and the bounds check both succeed.
    typed_class=g.binary('and',g.compare('uge',class_id,c(constants['JS_ASM_CLASS_UINT8C_ARRAY'],I16)),
                         g.compare('ule',class_id,c(constants['JS_ASM_CLASS_FLOAT64_ARRAY'],I16)))
    g.guard(typed_class,keyed_entry)
    # An unsigned comparison rejects negative keys and count zero on detached
    # views before dereferencing the data pointer.
    g.guard(g.compare('ult',index,g.load_field('array.count',obj)),slow)
    cases=[('UINT8C',I8,False),('INT8',I8,True),('UINT8',I8,False),
           ('INT16',I16,True),('UINT16',I16,False),('INT32',I32,True),
           ('UINT32',I32,False),('FLOAT32',F32,False),('FLOAT64',F64,False)]
    done=g.block('typed_result')
    results=[]
    def complete(value):
        packed=g.immediate(g.cast('bitcast',value,I64),8) if value.type==F64 else g.immediate(value,0)
        results.append((packed,g.current))
        g.jump(done)
    for n,(kind,type,signed) in enumerate(cases):
        load,other=g.block('load_'+kind.lower()),slow if n==len(cases)-1 else g.block('check_next_type')
        g.branch(g.compare('eq',class_id,c(constants['JS_ASM_CLASS_'+kind+'_ARRAY'],I16)),load,other)
        g.at(load)
        data=g.load_field('array.data',obj)
        width={I8:1,I16:2,I32:4,F32:4,F64:8}[type]
        pointer=g.address(data,g.cast('zext',index,I64),scale=width)
        value=g.load(pointer,type)
        if type in (I8,I16):value=g.cast('sext' if signed else 'zext',value,I32)
        if type==F32:value=g.cast('fpext',value,F64)
        if kind=='UINT32':
            floating,integer=g.block('uint32_double'),g.block('uint32_int')
            g.branch(g.compare('slt',value,c(0,I32)),floating,integer)
            g.at(floating);complete(g.cast('uitofp',value,F64))
            g.at(integer);complete(value)
        else:complete(value)
        if other!=slow:g.at(other)
    g.at(done)
    payload=g.merge(I64,[(v.payload,block) for v,block in results])
    tag=g.merge(I64,[(v.tag,block) for v,block in results])
    g.finish(g.immediate(payload,tag))
    g.at(keyed_entry).end('keyed_start')
    g.at(slow).slow()
    return g.build()
