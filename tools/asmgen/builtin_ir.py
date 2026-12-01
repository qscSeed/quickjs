"""Direct leaf calls with statically linked builtin-specific semantic exits."""
from ir import F64, I8, I16, I32, I64, c
from native_ir import N, P, define
from native_entry import publish


def supports(name):
    return name in ('call', 'tail_call', 'call_method', 'tail_call_method', 'call1', 'call2')


def char_code_at(p, argv, receiver, miss):
    p.guard(p.compare('eq', receiver[1], c(-7)), miss)
    index, tag = p.value(argv)
    p.guard(p.compare('eq', tag, c(0)), miss)
    string = p.cast('inttoptr', receiver[0], P)
    header = p.load(string, 0, I32)
    index = p.cast('trunc', index, I32)
    length = p.binary('and', header, c(0x7fffffff, I32))
    valid, absent, narrow, wide, done = [p.block(s) for s in
        ('in_range', 'out_of_range', 'latin1', 'utf16', 'code_unit')]
    p.branch(p.compare('ult', index, length), valid, absent)
    p.at(valid)
    index = p.cast('zext', index, I64)
    p.branch(p.compare('slt', header, c(0, I32)), wide, narrow)
    incoming = []
    for block, width, typ in [(narrow, 1, I8), (wide, 2, I16)]:
        p.at(block)
        address = p.address(string, p.C['JS_ASM_STRING_DATA'], index, width)
        incoming.append((p.cast('zext', p.load(address, 0, typ), I64), block))
        p.jump(done)
    p.at(absent).jump(done)
    p.at(done)
    return (p.merge(I64, incoming + [(c(0x7ff8000000000000), absent)]),
            p.merge(I64, [(c(0), narrow), (c(0), wide), (c(8), absent)]))


def imul(p, argv, receiver, miss):
    a, ta = p.value(argv)
    b, tb = p.value(argv, 16)
    p.guard(p.compare('eq', p.binary('or', ta, tb), c(0)), miss)
    product = p.binary('mul', p.cast('trunc', a, I32), p.cast('trunc', b, I32))
    return p.cast('zext', product, I64), c(0)


def sqrt(p, argv, receiver, miss):
    bits, tag = p.value(argv)
    integer = p.compare('eq', tag, c(0))
    p.guard(p.binary('or', integer, p.compare('eq', tag, c(8))), miss)
    d = p.choose(integer, p.cast('sitofp', p.cast('trunc', bits, I32), F64),
                 p.cast('bitcast', bits, F64))
    root = p.emit('fsqrt', F64, d)
    bits = p.cast('bitcast', root, I64)
    # JS_NewFloat64 uses an exact bitwise round trip. Saturation also makes
    # the conversion defined for NaN, infinity and values outside int32.
    i = p.emit('fptosi_sat', I32, root)
    back = p.cast('bitcast', p.cast('sitofp', i, F64), I64)
    exact = p.compare('eq', bits, back)
    return p.choose(exact, p.cast('zext', i, I64), bits), p.choose(exact, c(0), c(8))


def push(p, argv, receiver, miss):
    C = p.C
    p.guard(p.compare('eq', receiver[1], c(-1)), miss)
    obj = p.cast('inttoptr', receiver[0], P)
    p.guard(p.compare('eq', p.load(obj, C['JS_ASM_OBJECT_CLASS'], I16), c(C['JS_ASM_CLASS_ARRAY'], I16)), miss)
    flags = p.load(obj, C['JS_ASM_OBJECT_FLAGS'], I8)
    p.guard(p.compare('eq', p.binary('and', flags, c(18, I8)), c(18, I8)), miss)
    shape = p.load(obj, C['JS_ASM_OBJECT_SHAPE'], P)
    proto = p.load(shape, C['JS_ASM_SHAPE_PROTO'], P)
    check, ready = p.block('check_prototype'), p.block('check_length')
    p.branch(p.compare('eq', proto, c(0, P)), ready, check)
    p.at(check)
    flags = p.load(proto, C['JS_ASM_OBJECT_FLAGS'], I8)
    p.guard(p.compare('ne', p.binary('and', flags, c(1, I8)), c(0, I8)), miss)
    p.jump(ready)
    p.at(ready)
    length = p.load(obj, C['JS_ASM_OBJECT_PROP'], P)
    payload, tag = p.value(length)
    count = p.load(obj, C['JS_ASM_ARRAY_COUNT'], I32)
    p.guard(p.compare('eq', tag, c(0)), miss)
    p.guard(p.compare('eq', p.cast('trunc', payload, I32), count), miss)
    p.guard(p.compare('ult', count, c(0x7fffffff, I32)), miss)
    p.guard(p.compare('ult', count, p.load(obj, C['JS_ASM_ARRAY_CAPACITY'], I32)), miss)
    mask = p.cast('zext', p.load(shape, C['JS_ASM_SHAPE_HASH_MASK'], I32), I64)
    first = p.address(shape, C['JS_ASM_SHAPE_HASH_TABLE'] + 4, mask, 4)
    flags = p.load(first, 0, I32)
    writable = C['JS_ASM_PROP_WRITABLE'] << C['JS_ASM_SHAPE_PROP_FLAGS_SHIFT']
    p.guard(p.compare('ne', p.binary('and', flags, c(writable, I32)), c(0, I32)), miss)

    # A single new slot owns a duplicate. Its argument remains on the caller
    # stack and normal invocation cleanup will release that separate owner.
    value = p.value(argv)
    elements = p.load(obj, C['JS_ASM_ARRAY_VALUES'], P)
    slot = p.address(elements, 0, p.cast('zext', count, I64), C['JS_ASM_VALUE_SIZE'])
    p.retain(value)
    p.put(slot, 0, value)
    new_count = p.binary('add', count, c(1, I32))
    result = p.cast('zext', new_count, I64)
    p.store(length, 0, result)
    p.store(obj, C['JS_ASM_ARRAY_COUNT'], new_count)
    return result, c(0)


# Registration metadata identifies the leaves. Each is shared by all call opcodes.
BUILTINS = (
    ('CHAR_CODE_AT', 1, char_code_at),
    ('IMUL', 2, imul),
    ('SQRT', 1, sqrt),
    ('PUSH', 1, push),
)


def programs(C):
    return [describe_builtin(name, arity, leaf, C) for name, arity, leaf in BUILTINS]


def describe_builtin(name, arity, leaf, C):
    role = 'builtin_' + name.lower()
    # x7 is the call opcode's result continuation. Original operands stay
    # rooted until the caller consumes them, including across the static slow exit.
    define(role, 'call', (I64, I64, I64, I64, I64, I32, P, I64),
           'borrow rooted call operands; push retains one element')
    p = N(role, C)
    miss = p.block('builtin_slow')
    function, result = p.param(1), p.param(7)
    argc, argv = p.param(5), p.param(6)
    receiver = (p.param(3), p.param(4))
    p.guard(p.compare('eq', argc, c(arity, I32)), miss)
    ctx = p.reg('context')
    tick = p.load(ctx, C['JS_ASM_CTX_INTERRUPT'], I32)
    p.guard(p.compare('sgt', tick, c(1, I32)), miss)
    limit = p.load(p.reg('runtime'), C['JS_ASM_RT_STACK_LIMIT'], P)
    p.guard(p.compare('uge', p.address(p.reg('state'), -1024), limit), miss)
    bits, tag = leaf(p, argv, receiver, miss)
    p.store(ctx, C['JS_ASM_CTX_INTERRUPT'], p.binary('sub', tick, c(1, I32)))
    publish(p, C)
    p.end('native_builtin_result', result, bits, tag)
    p.at(miss).end('native_builtin_fallback', function, *receiver, argc, argv, result)
    return p.build()
