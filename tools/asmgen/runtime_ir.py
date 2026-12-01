"""Typed contracts for existing C semantic services and generator suspension.

Only the C ABI boundary is assembly. Decoding, guards, result/error decisions,
stack publication and dispatch selection are generated IR.
"""
from dataclasses import dataclass
from operations import Operation
from ir import Builder, JSValue, FrameRoot, I1, I32, I64, SLOT, c


@dataclass(frozen=True)
class Service:
    symbol: str
    result: str
    arguments: tuple = ()
    commit_error: bool = False
    stack_delta: int = 0
    marker: bool = False


SERVICES = {
    'push_atom_value': Service('js_asm_prop_push_atom_value','value',(I32,)),
    'private_symbol': Service('js_asm_prop_private_symbol','value',(I32,)),
    'object': Service('js_asm_prop_object','value'),
    'push_empty_string': Service('js_asm_prop_push_empty_string','value'),
    'fclosure': Service('js_asm_control_closure','value',('owned_value',),True),
    'fclosure8': Service('js_asm_control_closure','value',('owned_value',),True),
    'rest': Service('js_asm_control_rest','value',(I32,SLOT),True),
    'delete_var': Service('js_asm_rt_delete_global','bool',(I32,)),
    'invalid': Service('js_asm_control_invalid','error',(I32,)),
    'iterator_check_object': Service('js_asm_iter_bad_object','error'),
}
for _name,_delta,_marker in [('for_in_start',0,False),('for_in_next',2,False),
        ('for_of_start',2,True),('for_await_of_start',2,True),
        ('for_of_next',2,False),('for_await_of_next',1,False),('iterator_get_value_done',1,False)]:
    SERVICES[_name]=Service('js_asm_iter_'+_name,'stack',(SLOT,I32),stack_delta=_delta,marker=_marker)

for _name in ('define_class','define_class_computed'):
    SERVICES[_name]=Service('js_asm_rt_class','stack',(SLOT,I32,I32,I32))

SUSPENSIONS={'return_async':(0,3),'initial_yield':(3,0),'yield':(1,0),
             'yield_star':(2,0),'async_yield_star':(2,0),'await':(0,0)}


def runtime_operations():
    result=[Operation(n,'runtime',0,decoder='u32' if n in ('push_atom_value','private_symbol','delete_var','fclosure')
                      else 'u8' if n=='fclosure8' else 'u16' if n=='rest' else None,
                      bank='constants' if n.startswith('fclosure') else None,service=n)
            for n in ('push_atom_value','private_symbol','object','push_empty_string','fclosure','fclosure8','rest','delete_var')]
    result += [Operation('invalid','runtime',0,push_count=0,service='invalid'),
               Operation('iterator_check_object','runtime_guard',1,service='iterator_check_object')]
    for n,pop,push in [('for_in_start',1,1),('for_in_next',1,3),('for_of_start',1,3),
                      ('for_await_of_start',1,3),('for_of_next',3,5),('for_await_of_next',3,4),('iterator_get_value_done',2,3)]:
        result.append(Operation(n,'runtime_stack',pop,push_count=push,decoder='u8' if n=='for_of_next' else None,service=n))
    result += [Operation(n,'runtime_stack',3 if n.endswith('computed') else 2,push_count=3 if n.endswith('computed') else 2,decoder='atom_u8',service=n) for n in ('define_class','define_class_computed')]
    result += [Operation(n,'suspend',pop,push_count=push) for n,pop,push in
               [('return_async',1,0),('initial_yield',0,0),('yield',1,2),('yield_star',1,2),('async_yield_star',1,2),('await',1,1)]]
    result.append(Operation('using_dispose_init','sentinel',0,literal=0,tag=4))
    return result


def runtime_value(g):
    return JSValue(g.emit('runtime_lane',I64,lane=0),g.emit('runtime_lane',I64,lane=1),
                   'runtime','service.result')


def describe_runtime(spec,from_service=False):
    if spec.family=='suspend':
        g=Builder(spec);g.end('suspend',g.immediate(c(SUSPENSIONS[spec.name][0]),SUSPENSIONS[spec.name][1]));return g.build()
    if spec.family=='sentinel':
        g=Builder(spec);g.finish(g.immediate(c(0),4));return g.build()
    service=SERVICES[spec.service]
    g=Builder(spec,entry_abi='service_'+service.result if from_service else 'stack')
    if from_service:
        error=g.block('runtime_exception')
        if service.result=='value':
            value=runtime_value(g)
            if service.commit_error:
                g.end('runtime_finish',value)
                # Commit-on-error services publish their result first. Their
                # terminal performs the tag check after that VM update.
                g.blocks.remove(error)
            else:
                g.guard(g.emit('runtime_ok',I1),error)
                g.finish(value)
        elif service.result=='bool':
            result=g.emit('runtime_result',I32)
            g.guard(g.compare('sge',result,c(0,I32)),error)
            g.finish(g.compare('ne',result,c(0,I32)))
        else:
            result=g.emit('runtime_result',I32)
            g.guard(g.compare('eq',result,c(0,I32)),error)
            g.end('runtime_stack_finish')
        if error in g.blocks:g.at(error).end('raise')
    elif spec.family=='runtime_guard':
        fail=g.block('invalid_iterator_result')
        g.guard(g.tag_in(g.inputs[0],{-1}),fail)
        g.end('guard_pass')
        g.at(fail).end('service')
    else:
        decoded=g.decode(spec.decoder) if spec.decoder else None
        if spec.name.startswith('fclosure'):
            slot=g.frame_slot('constants',g.cast('zext',decoded,I64))
            args=(g.retain(g.load_value(slot,FrameRoot('constants'))),)
        elif spec.name=='rest':
            count=g.emit('state_scalar',I32,field='argc')
            start=g.choose(g.compare('ult',decoded,count),decoded,count)
            argv=g.emit('state_field',SLOT,field='argv')
            args=(g.binary('sub',count,start),g.address(argv,g.cast('zext',start,I64),16,0,SLOT))
        elif spec.name in ('define_class','define_class_computed'):
            atom=g.emit('extract',I32,decoded,index=0);flags=g.emit('extract',I32,decoded,index=1)
            args=(g.emit('vm_top',SLOT),atom,flags,c(int(spec.name.endswith('computed')),I32))
        elif spec.family=='runtime_stack':
            offset=g.binary('sub',c(-3,I32),decoded) if decoded is not None else c(0,I32)
            args=(g.emit('vm_top',SLOT),offset)
        elif spec.name=='invalid':args=(g.emit('current_opcode',I32),)
        else:args=(decoded,) if decoded is not None else ()
        g.end('service',*args)
    return g.build()


def verify_instruction(program,b,i,fail):
    from ir import STATE_SCALARS
    if i.op=='state_scalar':
        if i.args or i.attrs.get('field') not in STATE_SCALARS or i.result.type!=STATE_SCALARS[i.attrs['field']][0]:fail(b,'invalid typed VM-state scalar')
    elif i.op=='vm_top':
        if i.args or i.result.type!=SLOT or program.spec.family not in ('runtime_stack','service_plan'):fail(b,'VM top is reserved for explicit iterator services')
    elif i.op=='current_opcode':
        if i.args or i.result.type!=I32 or program.spec.name!='invalid':fail(b,'current opcode is only valid at the invalid entry')
    elif i.op=='runtime_ok':
        if i.args or i.result.type!=I1 or program.entry_abi not in ('service_value','binding_value','environment_value','environment_borrow','atom_property_value'):fail(b,'value status requires the C value-result ABI')
    elif i.args or i.result.type!=I64 or program.entry_abi not in ('service_value','binding_value','environment_value','environment_borrow','atom_property_value') or i.attrs.get('lane') not in (0,1):fail(b,'invalid C value-result lane')


def verify_terminal(program,b,t,fail):
    spec=program.spec
    service=SERVICES.get(spec.service)
    if t.op=='service':
        keyed_store=program.entry_abi=='keyed' and program.phase=='probe' and spec.name=='put_array_el'
        from transition_ir import valid as transition_valid
        transition_store=transition_valid(program) and program.phase=='fallback'
        if not service or program.entry_abi!='stack' and not keyed_store and not transition_store or len(t.args)!=len(service.arguments):fail(b,'undeclared C semantic service boundary')
        for arg,kind in zip(t.args,service.arguments):
            if kind=='owned_value':
                if not isinstance(arg,JSValue) or arg.ownership!='owned':fail(b,'C service must consume a retained value')
            elif kind in ('borrowed_value','input_value'):
                if not isinstance(arg,JSValue) or arg.ownership!=('borrowed' if kind=='borrowed_value' else 'input'):fail(b,'C service argument ownership differs from contract')
            elif not hasattr(arg,'type') or arg.type!=kind:fail(b,'C service argument type differs from contract')
    elif t.op=='plan_error':
        from service_plans import PLANS
        if spec.family!='service_plan' or not PLANS[spec.name].zero_error or program.entry_abi!='service_status' or program.release_stage or t.args:fail(b,'undeclared zero-status error service')
    elif t.op in ('identity','skip_service'):
        from service_plans import PLANS
        plan=PLANS.get(spec.name)
        if spec.family!='service_plan' or program.entry_abi!='stack' or not plan:fail(b,'undeclared guarded service shortcut')
        if t.op=='identity':
            if t.args or not plan.fast_tags or (spec.pop,spec.push)!=(1,1):fail(b,'identity path differs from its service descriptor')
        elif len(t.args)!=1 or t.args[0].type!=I32 or not t.args[0].constant or t.args[0].literal or not plan.call_tags:fail(b,'skipped service must produce success for an ignored value')
    elif t.op=='complete_service':
        from service_plans import verify_plan
        plan=verify_plan(spec)
        if program.entry_abi!='service_'+plan.result or len(t.args)!=1 or not 0<=program.release_stage<=len(plan.release):fail(b,'undeclared ownership completion stage')
        if plan.result=='value':
            if not isinstance(t.args[0],JSValue):fail(b,'completion must own the C value result')
        elif not hasattr(t.args[0],'type') or t.args[0].type!=I32:fail(b,'completion must preserve its integer result')
    elif t.op=='runtime_finish':
        if program.entry_abi not in ('service_value','binding_value','environment_value','environment_borrow','atom_property_value') or not service or not service.commit_error or len(t.args)!=1 or not isinstance(t.args[0],JSValue):fail(b,'undeclared commit-before-error result protocol')
    elif t.op=='runtime_stack_finish':
        if t.args or program.entry_abi!='service_stack' or spec.family!='runtime_stack':fail(b,'undeclared semantic stack-result protocol')
    elif t.op=='raise':
        if t.args or not program.entry_abi.startswith('service_'):fail(b,'exception exit requires a declared service continuation')
    elif t.op=='guard_pass':
        if t.args or spec.family!='runtime_guard':fail(b,'undeclared guard-only handler')
    elif t.op=='suspend':
        expected=SUSPENSIONS.get(spec.name)
        if not expected or spec.family!='suspend' or len(t.args)!=1 or not isinstance(t.args[0],JSValue) or not t.args[0].payload.constant or not t.args[0].tag.constant or (t.args[0].payload.literal,t.args[0].tag.literal)!=expected:fail(b,'generator suspension protocol differs from descriptor')


def verify_owners(program,b,t,live,inputs,facts,check_owner,fail):
    if t.op=='service':
        consumed=set()
        for arg in t.args:
            if isinstance(arg,JSValue):
                check_owner(b,arg)
                if arg.ownership=='borrowed':
                    if not arg.dependencies<=live|program.borrow_roots:fail(b,'C service borrowed a dead owner')
                else:
                    if arg.token not in live or arg.token in consumed:fail(b,'C service consumed a dead or duplicate owner')
                    consumed.add(arg.token)
        transferred=consumed & set(inputs)
        if live-consumed!=set(inputs)-transferred:fail(b,'C service boundary leaks an owned temporary')
        live.clear()
    elif t.op=='plan_error':
        if live!=set(inputs):fail(b,'error service must preserve its rooted inputs')
        live.clear()
    elif t.op in ('identity','skip_service'):
        from service_plans import PLANS
        plan=PLANS[program.spec.name]
        if live!=set(inputs):fail(b,'shortcut must preserve its original input owners')
        if t.op=='identity' and not facts[0]<=plan.fast_tags:fail(b,'identity path requires the already-converted tag proof')
        if t.op=='skip_service' and facts[0] & plan.call_tags:fail(b,'skipped service requires an inapplicable value proof')
        live.clear()
    elif t.op=='complete_service':
        from service_plans import PLANS
        plan=PLANS[program.spec.name]
        expected=set(inputs)
        if plan.result=='value':
            check_owner(b,t.args[0])
            if t.args[0].ownership!='runtime':fail(b,'completion must transfer its C result owner')
            expected.add('service.result')
        if live!=expected:fail(b,'completion leaks or loses an owner')
        live.clear()
    elif t.op=='runtime_finish':
        value=t.args[0];check_owner(b,value)
        if value.ownership!='runtime' or live!=set(inputs)|{'service.result'}:fail(b,'commit-before-error must transfer the C result owner')
        live.clear()
    elif t.op=='raise':
        expected=set(inputs)
        if program.entry_abi=='service_value':
            if facts[-1]!={6}:fail(b,'exception exit must prove an exception result')
            expected.add('service.result')
        if live!=expected:fail(b,'exception exit leaks a new owner')
        live.clear()
    else:
        if live!=set(inputs):fail(b,'boundary must preserve exactly its declared VM owners')
        if t.op=='guard_pass' and facts[0]!={-1}:fail(b,'iterator result requires an object guard')
        live.clear()


from service_plans import PLANS
SERVICES.update({name:plan.service for name,plan in PLANS.items()})
