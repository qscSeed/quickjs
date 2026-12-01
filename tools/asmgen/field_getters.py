"""Accessor reads after the shared shape lookup has selected a descriptor."""
from ir import I8, I16, I32, I64, OBJECT, JSValue, FrameRoot, c


def typed_array_length(g, C, receiver, slot, miss):
    """Prove the actual accessor is the intrinsic before reading the view.

    The preceding lookup covers own shadowing and every prototype edge. No
    cached shape/prototype assumptions survive a call into JavaScript.
    """
    g.guard(g.tag_in(receiver, {-1}), miss)
    obj = g.pointer(receiver, OBJECT)
    cls = g.load_field('object.class', obj)
    g.guard(g.binary('and',
                    g.compare('uge', cls, c(C['JS_ASM_CLASS_UINT8C_ARRAY'], I16)),
                    g.compare('ule', cls, c(C['JS_ASM_CLASS_FLOAT64_ARRAY'], I16))), miss)
    getter = g.load(g.address(slot, c(0), kind=OBJECT), OBJECT)
    g.guard(g.compare('ne', getter, c(0, OBJECT)), miss)
    g.guard(g.compare('eq', g.load_field('object.class', getter),
                      c(C['JS_ASM_CLASS_C_FUNCTION'], I16)), miss)
    g.guard(g.compare('eq', g.load_field('cfunc.prototype', getter),
                      c(C['JS_ASM_CFUNC_GETTER'], I8)), miss)
    code = g.load_field('cfunc.code', getter)
    g.guard(g.compare('eq', code, g.emit('typed_array_length_code', I64)), miss)
    # This is exactly the intrinsic's count, including zeroed detached and
    # out-of-bounds resizable views. No allocation, callback or owner is made.
    g.finish(g.load_field('array.count', obj))


def invoke(g, receiver, slot):
    raw = g.load_value(slot, receiver)
    missing, present = g.block('missing_getter'), g.block('getter_present')
    g.branch(g.compare('eq', raw.payload, c(0)), missing, present)
    g.at(missing).finish(g.immediate(c(0), 3))
    g.at(present)
    roots = raw.dependencies
    if g.entry_abi == 'field_extended':
        roots |= frozenset([FrameRoot('realm').owner])
    getter = JSValue(raw.payload, c(-1), 'borrowed', dependencies=roots)
    # Accessors can delete their own descriptors, including during polling.
    g.end('field_getter', g.retain(getter))


def verify_terminal(program, b, t, fail):
    if (program.spec.family != 'field' or len(t.args) != 1 or
            not isinstance(t.args[0], JSValue) or t.args[0].ownership != 'owned' or
            t.args[0].tag != c(-1)):
        fail(b, 'getter entry requires its retained descriptor function')
    definitions = {i.result: i for block in program.blocks for i in block.instructions}
    payload = definitions.get(t.args[0].payload)
    if not payload or payload.op != 'load_payload' or program.inputs[0].owner not in t.args[0].dependencies:
        fail(b, 'getter entry requires its retained descriptor function')


def terminal(f, t):
    payload, tag = f.pack(t.args[0])
    if f.cached:
        f.store_value('%vmsp', -16, '%entry_payload', '%entry_tag')
    f.terminal('property_getter',
               ['b '+f.m.symbol('qjs_bc_resume_native_property_getter_'+f.spec.name)],
               [('x0', payload), ('x1', tag)])


def programs(op, C):
    from native_ir import N, P, define
    role = lambda phase: 'property_getter'+('_'+phase if phase else '')+'_'+op.name
    for phase, args in [('', (I64, I64)), ('result', (I64, I64)), ('released', ())]:
        define(role(phase), op.name, args,
               'retained getter released on success, exception, poll and overflow before receiver completion')
    out = []
    p = N(role(''), C)
    getter = (p.param(0), p.param(1)); state = p.reg('state'); sp = p.reg('sp')
    p.put(state, C['JS_ASM_SCRATCH'], getter)
    cls = p.load(p.cast('inttoptr', getter[0], P), C['JS_ASM_OBJECT_CLASS'], I16)
    fast, slow = p.block('JS_getter'), p.block('C_getter')
    p.branch(p.compare('eq', cls, c(C['JS_ASM_CLASS_BYTECODE'], I16)), fast, slow)
    for block, native in [(fast, True), (slow, False)]:
        p.at(block)
        p.end('native_getter_invoke', *getter, *p.value(sp, -16), c(0, I32), sp, fast=native)
    out.append(p.build())
    p = N(role('result'), C)
    value = (p.param(0), p.param(1)); state = p.reg('state')
    p.put(state, C['JS_ASM_SCRATCH']+16, value)
    getter = p.value(state, C['JS_ASM_SCRATCH'])
    dead = p.dec(getter)
    destroy, finish = p.block('destroy_getter'), p.block('getter_released')
    p.branch(dead, destroy, finish)
    p.at(destroy); p.service('destroy', getter, role('released'))
    p.at(finish); p.jump_native('property_result_'+op.name, *value)
    out.append(p.build())
    p = N(role('released'), C)
    p.jump_native('property_result_'+op.name, *p.value(p.reg('state'), C['JS_ASM_SCRATCH']+16))
    out.append(p.build())
    return out


def bridges(ops, export, sym):
    from frames import publish_state
    from native_ir import symbol
    out = []
    for op in ops:
        if op.family != 'field':
            continue
        result = sym(symbol('property_getter_result_'+op.name))
        slow = 'qjs_bc_property_getter_C_'+op.name
        out += [export('qjs_bc_property_getter_JS_'+op.name),
                '    adr x16, '+sym(slow)+'\n    bl Ljs_getter_enter\n    b '+result+'\n',
                export(slow), publish_state(),
                '    CALL_C js_asm_rt_call_getter\n    b '+result+'\n']
    return ''.join(out)
