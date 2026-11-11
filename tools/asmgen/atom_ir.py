"""Linear atom resources across property C calls and JSValue completions."""
from ir import Builder,JSValue,I1,I32,I64,c


def phases(plan):return ('atom','property') if plan.atom_slot is not None else ()


def describe_atom(spec,phase=''):
    from service_plans import PLANS,arguments
    plan=PLANS[spec.name]
    g=Builder(spec,entry_abi='atom_result' if phase=='atom' else 'atom_property_'+plan.result if phase else 'stack')
    g.phase=phase
    if phase=='atom':
        atom=g.emit('atom_result',I32)
        error=g.block('atom_conversion_exception');g.guard(g.emit('atom_nonzero',I1),error)
        g.end('atom_property',atom,*arguments(g,plan,None,atom))
        g.at(error).end('atom_raise')
    elif phase=='property':
        if plan.result=='value':
            result=JSValue(g.emit('runtime_lane',I64,lane=0),g.emit('runtime_lane',I64,lane=1),'runtime','service.result')
        else:result=g.emit('runtime_result',I32)
        g.end('atom_free',g.emit('atom_aux',I32),result)
    else:
        if plan.object_guard is not None:
            error=g.block('invalid_receiver');g.guard(g.tag_in(g.inputs[plan.object_guard],{-1}),error)
            main=g.current;g.at(error).end('atom_guard_error');g.at(main)
        if plan.alternate_symbol:
            alternate,convert=g.block('brand_object'),g.block('property_name')
            g.branch(g.tag_in(g.inputs[plan.atom_slot],{-1}),alternate,convert)
            g.at(alternate).end('atom_alternate',*(g.operand_value(g.inputs[slot]) for slot in plan.alternate_args))
            g.at(convert)
        g.end('atom_convert',g.operand_value(g.inputs[plan.atom_slot]))
    return g.build()


def verify_instruction(program,b,i,fail):
    from service_plans import PLANS
    plan=PLANS.get(program.spec.name)
    if not plan or plan.atom_slot is None or i.args:fail(b,'atom result requires a declared resource protocol')
    if i.op in ('atom_result','atom_nonzero'):
        if program.phase!='atom' or i.result.type!=(I1 if i.op=='atom_nonzero' else I32):fail(b,'atom conversion result ABI mismatch')
    elif program.phase!='property' or i.result.type!=I32:fail(b,'atom handle is not live at this continuation')


def verify_terminal(program,b,t,fail):
    from service_plans import PLANS
    from runtime_ir import verify_terminal as service_types
    plan=PLANS.get(program.spec.name)
    if not plan or plan.atom_slot is None:fail(b,'undeclared atom service')
    definitions={i.result.id:i for block in program.blocks for i in block.instructions}
    def origin(value,op):return not value.constant and value.id in definitions and definitions[value.id].op==op
    if t.op=='atom_convert':
        if program.entry_abi!='stack' or len(t.args)!=1 or not isinstance(t.args[0],JSValue) or t.args[0].ownership!='borrowed' or t.args[0].dependencies!=frozenset(['input.'+str(plan.atom_slot)]):fail(b,'atom conversion requires its original rooted key')
    elif t.op=='atom_property':
        if program.phase!='atom' or not t.args or t.args[0].type!=I32:fail(b,'atom property call requires its converted handle')
        if not origin(t.args[0],'atom_result'):fail(b,'property call substituted a different atom resource')
        for arg,description in zip(t.args[1:],plan.args):
            if description[0]=='atom' and arg!=t.args[0]:fail(b,'property argument must use its owned atom handle')
        from ir import Terminator
        # Argument/owner contracts are exactly those of the eventual service;
        # the extra first scalar is the separately preserved atom resource.
        proxy=Terminator('service',t.args[1:],{},t.source)
        from dataclasses import replace
        service_types(replace(program,entry_abi='stack'),b,proxy,fail)
    elif t.op=='atom_free':
        if program.phase!='property' or len(t.args)!=2 or t.args[0].type!=I32:fail(b,'atom release requires its saved handle and C result')
        if not origin(t.args[0],'atom_aux'):fail(b,'atom release substituted a different resource')
        if plan.result=='value':
            if not isinstance(t.args[1],JSValue):fail(b,'atom release must preserve its owned C value')
        elif not hasattr(t.args[1],'type') or t.args[1].type!=I32:fail(b,'atom release must preserve its integer C result')
    elif t.op=='atom_raise':
        if program.phase!='atom' or t.args:fail(b,'atom-conversion exception has no live allocated handle')
    elif t.op=='atom_guard_error':
        if program.entry_abi!='stack' or plan.object_guard is None or t.args:fail(b,'undeclared property receiver error')
    elif t.op=='atom_alternate':
        if program.entry_abi!='stack' or not plan.alternate_symbol or len(t.args)!=len(plan.alternate_args) or any(not isinstance(arg,JSValue) or arg.ownership!='borrowed' or arg.dependencies!=frozenset(['input.'+str(slot)]) for arg,slot in zip(t.args,plan.alternate_args)):fail(b,'brand alternate requires its original rooted operands')


def verify_owners(program,b,t,live,inputs,facts,check_owner,fail):
    from service_plans import PLANS
    plan=PLANS[program.spec.name]
    expected=set(inputs)
    if program.phase in ('atom','property'):expected.add('resource.atom')
    if program.entry_abi=='atom_property_value':expected.add('service.result')
    if t.op=='atom_property':
        if facts[-1]!={1}:fail(b,'property call requires a nonzero owned atom')
        for arg in t.args[1:]:
            if isinstance(arg,JSValue):
                check_owner(b,arg)
                if arg.ownership=='owned':expected.add(arg.token)
        if live!=expected:fail(b,'property call loses or leaks an owner')
    elif t.op=='atom_raise':
        if facts[-1]!={0} or live!=expected:fail(b,'atom-conversion exception must prove a null handle')
    elif t.op=='atom_free':
        if plan.result=='value':
            check_owner(b,t.args[1])
            if t.args[1].ownership!='runtime':fail(b,'atom release must preserve the C result owner')
        if live!=expected:fail(b,'atom release loses its handle or retained result')
    else:
        if live!=expected:fail(b,'atom entry boundary leaks a temporary owner')
        if t.op=='atom_alternate' and facts[plan.atom_slot]!={-1}:fail(b,'brand alternate lacks an object-key proof')
        if t.op=='atom_guard_error' and -1 in facts[plan.object_guard]:fail(b,'receiver error requires a non-object proof')
    live.clear()
