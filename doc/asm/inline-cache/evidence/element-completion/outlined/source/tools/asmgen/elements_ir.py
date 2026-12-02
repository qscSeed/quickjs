"""Non-fast array descriptors live outside dense/typed handler regions.

The tail boundary preserves original operands in their existing stack/cache ABI.
This region rechecks its receiver/key; no guard fact is trusted across a jump.
It consumes no bytecode operand: the primary handler already decoded feedback.
"""
from ir import Builder,OBJECT,I16,c
NAMES=('get_array_el','get_array_el2','get_array_el3','put_array_el')


def valid(p):
    if p.entry_abi!='elements' or p.phase!='sparse_elements' or p.spec.name not in NAMES:return False
    from operations import operations
    return p.spec==next(s for s in operations() if s.name==p.spec.name)


def describe(spec,C):
    from own_property import sparse_slot
    g=Builder(spec,entry_abi='elements');g.phase='sparse_elements'
    store=spec.name=='put_array_el';key=g.inputs[1 if store else 0];receiver=g.inputs[-1]
    slow=g.block('property_service')
    g.guard(g.binary('and',g.tag_in(receiver,{-1}),g.tag_in(key,{0})),slow)
    obj=g.pointer(receiver,OBJECT)
    g.guard(g.compare('eq',g.load_field('object.class',obj),c(C['JS_ASM_CLASS_ARRAY'],I16)),slow)
    slot=sparse_slot(g,C,obj,key,receiver,slow,store=store)
    if store:
        from heap_ir import replace
        replace(g,slot,g.move_operand(g.inputs[0]),receiver)
    else:g.finish(g.retain(g.load_value(slot,receiver)))
    g.at(slow)
    if store:
        from service_plans import PLANS,arguments
        g.end('service',*arguments(g,PLANS[spec.name],None))
    else:g.slow()
    return g.build()


def symbol(spec,cached):return 'qjs_bc_resume_elements_'+('cached_' if cached else 'plain_')+spec.name


def add(module,spec,cached):
    from backend import Function
    function=Function(module,describe(spec,module.c),cached,entry_name=symbol(spec,cached))
    module.functions.append(function.lower());module.manifest.append(function.manifest())
    module.source_map[function.name]=function.mapping()


def verify_terminal(p,b,t,fail):
    if t.args or p.entry_abi!='stack' or p.spec.name not in NAMES:
        fail(b,'sparse elements entry requires original property operands')
    from operations import operations
    if p.spec!=next(s for s in operations() if s.name==p.spec.name):
        fail(b,'sparse elements entry requires its canonical operation')


def terminal(f,t):
    bindings=[('x0','%entry_payload'),('x1','%entry_tag')] if f.cached else []
    f.terminal('IR_continuation',['b '+f.m.symbol(symbol(f.spec,f.cached))],bindings)
