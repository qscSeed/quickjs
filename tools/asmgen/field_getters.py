"""Accessor reads after the shared shape lookup has selected a descriptor."""
from ir import I8, I16, I32, I64, OBJECT, c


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


def verify_terminal(program, b, t, fail):
    from ir import SLOT
    definitions = {i.result: i for block in program.blocks for i in block.instructions}
    if program.spec.family != 'field' or tuple(v.type for v in t.args) != (I32, SLOT):
        fail(b, 'accessor entry requires its selected descriptor')
    flags, slot = (definitions.get(v) for v in t.args)
    if (not flags or flags.op != 'field' or flags.attrs.get('field') != 'property.flags' or
            not slot or slot.op != 'address'):
        fail(b, 'accessor entry requires its selected descriptor')
    values = definitions.get(slot.args[0])
    if not values or values.op != 'field' or values.attrs.get('field') != 'object.values':
        fail(b, 'accessor entry requires its selected descriptor values')


def terminal(f, t):
    flags = f.assign(f.temp(), f'zext {f.typed(t.args[0])} to i64')
    slot = f.assign(f.temp(), f'ptrtoint {f.typed(t.args[1])} to i64')
    if f.cached:
        f.store_value('%vmsp', -16, '%entry_payload', '%entry_tag')
    f.terminal('property_accessor',
               ['b '+f.m.symbol('qjs_bc_resume_native_property_accessor_'+f.spec.name)],
               [('x0', flags), ('x1', slot)])


def programs(op, C):
    from native_ir import N, P, define
    result_role=('property_key_result_' if op.family=='indexed' else 'property_result_')+op.name
    role = lambda phase: 'property_getter'+('_'+phase if phase else '')+'_'+op.name
    for phase, args in [('', (I64, I64)), ('result', (I64, I64)), ('released', ())]:
        define(role(phase), op.name, args,
               'retained getter released on success, exception, poll and overflow before receiver completion')
    define('property_accessor_'+op.name, op.name, (I32, P),
           'borrow selected descriptor until its getter is retained, before any callback')
    out = []
    p = N('property_accessor_'+op.name, C)
    flags, slot = p.param(0), p.param(1)
    accessor, fallback = p.block('accessor'), p.block('other_descriptor')
    mask = C['JS_ASM_PROP_TMASK'] << C['JS_ASM_SHAPE_PROP_FLAGS_SHIFT']
    getset = C['JS_ASM_PROP_GETSET'] << C['JS_ASM_SHAPE_PROP_FLAGS_SHIFT']
    p.branch(p.compare('eq', p.binary('and', flags, c(mask, I32)), c(getset, I32)), accessor, fallback)
    p.at(fallback); p.jump_native('property_start_'+op.name)
    p.at(accessor)
    payload = p.load(slot)
    present, missing = p.block('getter_present'), p.block('missing_getter')
    p.branch(p.compare('ne', payload, c(0)), present, missing)
    p.at(missing); p.jump_native(result_role, c(0), c(3))
    p.at(present)
    getter = (payload, c(-1))
    # The receiver/realm roots this descriptor up to this no-C handoff.
    # Retain before polling: a getter or callback can delete its descriptor.
    p.retain(getter); p.jump_native(role(''), *getter)
    out.append(p.build())
    p = N(role(''), C)
    getter = (p.param(0), p.param(1)); state = p.reg('state'); sp = p.reg('sp')
    p.put(state, C['JS_ASM_SCRATCH'], getter)
    cls = p.load(p.cast('inttoptr', getter[0], P), C['JS_ASM_OBJECT_CLASS'], I16)
    fast, slow = p.block('JS_getter'), p.block('C_getter')
    p.branch(p.compare('eq', cls, c(C['JS_ASM_CLASS_BYTECODE'], I16)), fast, slow)
    for block, native in [(fast, True), (slow, False)]:
        p.at(block)
        p.end('native_getter_invoke', *getter, *p.value(sp, -32 if op.family=='indexed' else -16), c(0, I32), sp, fast=native)
    out.append(p.build())
    p = N(role('result'), C)
    value = (p.param(0), p.param(1)); state = p.reg('state')
    p.put(state, C['JS_ASM_SCRATCH']+16, value)
    getter = p.value(state, C['JS_ASM_SCRATCH'])
    dead = p.dec(getter)
    destroy, finish = p.block('destroy_getter'), p.block('getter_released')
    p.branch(dead, destroy, finish)
    p.at(destroy); p.service('destroy', getter, role('released'))
    p.at(finish); p.jump_native(result_role, *value)
    out.append(p.build())
    p = N(role('released'), C)
    p.jump_native(result_role, *p.value(p.reg('state'), C['JS_ASM_SCRATCH']+16))
    out.append(p.build())
    return out


def bridges(ops, export, sym):
    from frames import publish_state
    from native_ir import symbol
    out = []
    for op in ops:
        if op.family not in ('field','indexed'):
            continue
        result = sym(symbol('property_getter_result_'+op.name))
        slow = 'qjs_bc_property_getter_C_'+op.name
        out += [export('qjs_bc_property_getter_JS_'+op.name),
                '    adr x16, '+sym(slow)+'\n    bl Ljs_getter_enter\n    b '+result+'\n',
                export(slow), publish_state(),
                '    CALL_C js_asm_rt_call_getter\n    b '+result+'\n']
    return ''.join(out)
