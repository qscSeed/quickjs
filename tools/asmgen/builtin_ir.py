"""Direct leaf calls with statically linked builtin-specific semantic exits."""
from ir import F64, I8, I16, I32, I64, c
from native_ir import N, P, define
from native_entry import publish


def supports(name):
    return name in ('call', 'tail_call', 'call_method', 'tail_call_method', 'call0', 'call1', 'call2', 'call3')


def arguments(p, argv, count):
    """Read only actual arguments; builtin formals default to undefined."""
    argc = p.param(5)
    full, short, done = [p.block(s) for s in ('arguments_present', 'arguments_missing', 'arguments_ready')]
    p.branch(p.compare('uge', argc, c(count, I32)), full, short)
    p.at(full)
    values = [p.value(argv, i * 16) for i in range(count)]
    full_end = p.current
    p.jump(done)
    p.at(short)
    missing = []
    for i in range(count):
        have, absent, joined = [p.block(s) for s in ('argument_present', 'argument_undefined', 'argument_ready')]
        p.branch(p.compare('ugt', argc, c(i, I32)), have, absent)
        p.at(have)
        bits, tag = p.value(argv, i * 16)
        p.jump(joined)
        p.at(absent).jump(joined)
        p.at(joined)
        missing.append((p.merge(I64, [(bits, have), (c(0), absent)]),
                        p.merge(I64, [(tag, have), (c(3), absent)])))
    short_end = p.current
    p.jump(done)
    p.at(done)
    return [(p.merge(I64, [(a, full_end), (b, short_end)]),
             p.merge(I64, [(ta, full_end), (tb, short_end)]))
            for (a, ta), (b, tb) in zip(values, missing)]


def primitive_number(p, value, miss):
    bits, tag = value
    scalar = p.compare('ule', tag, c(3))
    floating = p.compare('eq', tag, c(8))
    p.guard(p.binary('or', scalar, floating), miss)
    integer = p.choose(p.compare('ule', tag, c(1)), p.cast('trunc', bits, I32), c(0, I32))
    number = p.choose(floating, p.cast('bitcast', bits, F64), p.cast('sitofp', integer, F64))
    return p.choose(p.compare('eq', tag, c(3)), p.cast('bitcast', c(0x7ff8000000000000), F64), number)


def word32(p, value, miss):
    """ECMAScript ToUint32 for numeric and non-string primitive values."""
    bits, tag = value
    scalar, floating, done = [p.block(s) for s in ('word32_scalar', 'word32_double', 'word32_ready')]
    p.branch(p.compare('ule', tag, c(3)), scalar, floating)
    p.at(scalar)
    small = p.choose(p.compare('ule', tag, c(1)), p.cast('trunc', bits, I32), c(0, I32))
    p.jump(done)
    p.at(floating)
    p.guard(p.compare('eq', tag, c(8)), miss)
    exponent = p.binary('and', p.binary('lshr', bits, c(52)), c(2047))
    exponent = p.binary('sub', exponent, c(1023))
    nonzero, zero = p.block('word32_significand'), p.block('word32_zero')
    # Exponents < 0 truncate to zero. Exponents >= 84 are multiples of 2**32;
    # this also handles NaN/infinity without an undefined FP conversion.
    p.branch(p.compare('ult', exponent, c(84)), nonzero, zero)
    p.at(zero).jump(done)
    p.at(nonzero)
    significand = p.binary('or', p.binary('and', bits, c((1 << 52) - 1)), c(1 << 52))
    left, right, signed = [p.block(s) for s in ('word32_left', 'word32_right', 'word32_sign')]
    p.branch(p.compare('ugt', exponent, c(52)), left, right)
    p.at(left)
    up = p.cast('trunc', p.binary('shl', significand, p.binary('sub', exponent, c(52))), I32)
    p.jump(signed)
    p.at(right)
    down = p.cast('trunc', p.binary('lshr', significand, p.binary('sub', c(52), exponent)), I32)
    p.jump(signed)
    p.at(signed)
    magnitude = p.merge(I32, [(up, left), (down, right)])
    result = p.choose(p.compare('slt', bits, c(0)), p.binary('sub', c(0, I32), magnitude), magnitude)
    p.jump(done)
    p.at(done)
    return p.merge(I32, [(small, scalar), (c(0, I32), zero), (result, signed)])


def char_code_at(p, argv, receiver, miss):
    if p.spec.service == 'builtin_char_code_at':
        string = p.cast('inttoptr', receiver[0], P)
        header = p.load(string, 0, I32)
        length = p.binary('and', header, c(0x7fffffff, I32))
        index = p.cast('trunc', p.builtin_index, I32)
        valid, absent = p.block('in_range'), p.block('out_of_range')
        p.branch(p.compare('ult', index, length), valid, absent)
        p.at(valid)
        return code_unit(p, string, header, index, absent)
    p.guard(p.binary('or', p.compare('eq', receiver[1], c(-7)),
                    p.compare('eq', receiver[1], c(-6))), miss)
    value, = arguments(p, argv, 1)
    integer, converted, indexed = [p.block(s) for s in ('index_integer', 'index_convert', 'index_ready')]
    p.branch(p.compare('eq', value[1], c(0)), integer, converted)
    p.at(integer)
    direct = p.cast('trunc', value[0], I32)
    p.jump(indexed)
    p.at(converted)
    number = primitive_number(p, value, miss)
    converted_index = p.emit('fptosi_sat', I32, number)
    convert_end = p.current
    p.jump(indexed)
    p.at(indexed)
    index = p.merge(I32, [(direct, integer), (converted_index, convert_end)])
    string = p.cast('inttoptr', receiver[0], P)
    header = p.load(string, 0, I32)
    length = p.binary('and', header, c(0x7fffffff, I32))
    valid, absent = p.block('in_range'), p.block('out_of_range')
    p.branch(p.compare('ult', index, length), valid, absent)
    p.at(valid)
    # Like V8's indirect-string access, walk the selected rope branch instead
    # of flattening the entire receiver. Children remain owned by the receiver.
    start = p.current
    loop, rope, flat = [p.block(s) for s in ('string_node', 'rope_node', 'flat_string')]
    p.jump(loop)
    p.at(loop)
    node = p.merge(P, [(string, start)])
    node_tag = p.merge(I64, [(receiver[1], start)])
    position = p.merge(I32, [(index, start)])
    p.branch(p.compare('eq', node_tag, c(-7)), flat, rope)
    p.at(rope)
    left_bits, left_tag = p.value(node, p.C['JS_ASM_ROPE_LEFT'])
    right_bits, right_tag = p.value(node, p.C['JS_ASM_ROPE_RIGHT'])
    left_ptr = p.cast('inttoptr', left_bits, P)
    left_length = p.binary('and', p.load(left_ptr, 0, I32), c(0x7fffffff, I32))
    take_left = p.compare('ult', position, left_length)
    child = p.cast('inttoptr', p.choose(take_left, left_bits, right_bits), P)
    child_tag = p.choose(take_left, left_tag, right_tag)
    child_position = p.choose(take_left, position, p.binary('sub', position, left_length))
    p.jump(loop)
    p.add_incoming(node, child, rope)
    p.add_incoming(node_tag, child_tag, rope)
    p.add_incoming(position, child_position, rope)
    p.at(flat)
    string = node
    header = p.load(string, 0, I32)
    return code_unit(p, string, header, position, absent)


def code_unit(p, string, header, position, absent):
    narrow, wide, done = p.block('latin1'), p.block('utf16'), p.block('code_unit')
    index = p.cast('zext', position, I64)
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
    av, bv = arguments(p, argv, 2)
    fast, convert, done = [p.block(s) for s in ('multiply_integers', 'convert_multiply', 'multiply_result')]
    p.branch(p.compare('eq', p.binary('or', av[1], bv[1]), c(0)), fast, convert)
    p.at(fast)
    direct = p.binary('mul', p.cast('trunc', av[0], I32), p.cast('trunc', bv[0], I32))
    p.jump(done)
    p.at(convert)
    a = word32(p, av, miss)
    b = word32(p, bv, miss)
    converted = p.binary('mul', a, b)
    convert_end = p.current
    p.jump(done)
    p.at(done)
    product = p.merge(I32, [(direct, fast), (converted, convert_end)])
    return p.cast('zext', product, I64), c(0)


def sqrt(p, argv, receiver, miss):
    value, = arguments(p, argv, 1)
    d = primitive_number(p, value, miss)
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
    single_argument = p.spec.service == 'builtin_push'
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
    argc = p.param(5)
    if single_argument:
        p.guard(p.compare('ult', count, c(0x7fffffff, I32)), miss)
        new_length = p.cast('zext', p.binary('add', count, c(1, I32)), I64)
    else:
        new_length = p.binary('add', p.cast('zext', count, I64), p.cast('zext', argc, I64))
        p.guard(p.compare('ule', new_length, c(0x7fffffff)), miss)
    mask = p.cast('zext', p.load(shape, C['JS_ASM_SHAPE_HASH_MASK'], I32), I64)
    first = p.address(shape, C['JS_ASM_SHAPE_HASH_TABLE'] + 4, mask, 4)
    flags = p.load(first, 0, I32)
    writable = C['JS_ASM_PROP_WRITABLE'] << C['JS_ASM_SHAPE_PROP_FLAGS_SHIFT']
    p.guard(p.compare('ne', p.binary('and', flags, c(writable, I32)), c(0, I32)), miss)
    # No semantic fallback remains. Commit the checked tick before allocating
    # or appending, so context/tick need not stay live across the append loop.
    ctx, tick = p.builtin_tick
    p.store(ctx, C['JS_ASM_CTX_INTERRUPT'], p.binary('sub', tick, c(1, I32)))
    p.builtin_tick = None
    available, grow = p.block('append_in_capacity'), p.block('grow_elements')
    capacity = p.load(obj, C['JS_ASM_ARRAY_CAPACITY'], I32)
    fits = (p.compare('ult', count, capacity) if single_argument else
            p.compare('ule', new_length, p.cast('zext', capacity, I64)))
    p.branch(fits, available, grow)
    p.at(grow)
    # Allocate only; the typed continuation resumes the append in IR.
    p.end('native_builtin_push_grow', p.param(1), *receiver, argc, argv, p.param(7))
    p.at(available)
    append(p, obj, argv, argc, count, new_length, length, single=single_argument)
    return new_length, c(0)


def append(p, obj, argv, argc, count, new_length, length, single=False):
    C = p.C
    elements = p.load(obj, C['JS_ASM_ARRAY_VALUES'], P)
    slot = p.address(elements, 0, p.cast('zext', count, I64), C['JS_ASM_VALUE_SIZE'])
    if single:
        value = p.value(argv)
        p.retain(value)
        p.put(slot, 0, value)
        p.store(length, 0, new_length)
        p.store(obj, C['JS_ASM_ARRAY_COUNT'], p.cast('trunc', new_length, I32))
        return
    single, multiple, appended = [p.block(s) for s in ('append_one', 'append_many', 'append_complete')]
    p.branch(p.compare('eq', argc, c(1, I32)), single, multiple)
    p.at(single)
    value = p.value(argv)
    p.retain(value)
    p.put(slot, 0, value)
    p.jump(appended)
    p.at(multiple)
    start = p.current
    loop, body = p.block('append_loop'), p.block('append_argument')
    p.jump(loop)
    p.at(loop)
    i = p.merge(I32, [(c(0, I32), start)])
    p.branch(p.compare('ult', i, argc), body, appended)
    p.at(body)
    index = p.cast('zext', i, I64)
    value = p.value(p.address(argv, index=index, scale=16))
    p.retain(value)
    p.put(p.address(slot, index=index, scale=16), 0, value)
    next_ = p.binary('add', i, c(1, I32))
    p.jump(loop)
    p.add_incoming(i, next_, body)
    p.at(appended)
    p.store(length, 0, new_length)
    p.store(obj, C['JS_ASM_ARRAY_COUNT'], p.cast('trunc', new_length, I32))


# Registration metadata identifies the leaves. Each is shared by all call opcodes.
BUILTINS = (
    ('CHAR_CODE_AT', 1, char_code_at),
    ('IMUL', 2, imul),
    ('SQRT', 1, sqrt),
    ('PUSH', 1, push),
)


def programs(C):
    result = [describe_builtin(name, arity, leaf, C) for name, arity, leaf in BUILTINS]
    result.append(describe_builtin('CHAR_CODE_AT', 1, char_code_at, C, role='builtin_char_code_at_general'))
    result.append(describe_builtin('PUSH', 1, push, C, role='builtin_push_variadic'))
    define('builtin_push_after_grow', 'call', (I32, P, I32, P, I64),
           'allocator borrows receiver and arguments; IR append duplicates each element')
    p = N('builtin_push_after_grow', C)
    status, obj, argc, argv, link = [p.param(i) for i in range(5)]
    ready, error = p.block('allocation_ready'), p.block('allocation_exception')
    p.branch(p.compare('eq', status, c(0, I32)), ready, error)
    p.at(error).end('native_builtin_result', link, c(0), c(6))
    p.at(ready)
    count = p.load(obj, C['JS_ASM_ARRAY_COUNT'], I32)
    new_length = p.binary('add', p.cast('zext', count, I64), p.cast('zext', argc, I64))
    length = p.load(obj, C['JS_ASM_OBJECT_PROP'], P)
    append(p, obj, argv, argc, count, new_length, length)
    publish(p, C)
    p.end('native_builtin_result', link, new_length, c(0))
    result.append(p.build())
    return result


def describe_builtin(name, arity, leaf, C, role=None):
    role = role or 'builtin_' + name.lower()
    # x7 is the call opcode's result continuation. Original operands stay
    # rooted until the caller consumes them, including across the static slow exit.
    parameters = (I64, I64, I64, I64, I64, I32, P, I64)
    ownership = 'borrow rooted call operands; push duplicates each appended element'
    define(role, 'call', parameters, ownership)
    if role == 'builtin_push':
        define('builtin_push_variadic', 'call', parameters, ownership)
    if role == 'builtin_char_code_at':
        define('builtin_char_code_at_general', 'call', parameters, ownership)
    p = N(role, C)
    miss = p.block('builtin_slow')
    function, result = p.param(1), p.param(7)
    argc, argv = p.param(5), p.param(6)
    receiver = (p.param(3), p.param(4))
    if role == 'builtin_char_code_at':
        general = p.block('general_string_access')
        p.guard(p.compare('eq', argc, c(1, I32)), general)
        p.guard(p.compare('eq', receiver[1], c(-7)), general)
        index, tag = p.value(argv)
        p.guard(p.compare('eq', tag, c(0)), general)
        p.builtin_index = index
        fast = p.current
        p.at(general).jump_native('builtin_char_code_at_general', c(0), function, c(-1),
                                 *receiver, argc, argv, result)
        p.at(fast)
    if role == 'builtin_push':
        one, many = p.block('one_argument'), p.block('other_argument_count')
        p.branch(p.compare('eq', argc, c(1, I32)), one, many)
        p.at(many).jump_native('builtin_push_variadic', c(0), function, c(-1),
                              *receiver, argc, argv, result)
        p.at(one)
    ctx = p.reg('context')
    tick = p.load(ctx, C['JS_ASM_CTX_INTERRUPT'], I32)
    p.guard(p.compare('sgt', tick, c(1, I32)), miss)
    limit = p.load(p.reg('runtime'), C['JS_ASM_RT_STACK_LIMIT'], P)
    p.guard(p.compare('uge', p.address(p.reg('state'), -1024), limit), miss)
    p.builtin_tick = ctx, tick
    bits, tag = leaf(p, argv, receiver, miss)
    if p.builtin_tick is not None:
        p.store(ctx, C['JS_ASM_CTX_INTERRUPT'], p.binary('sub', tick, c(1, I32)))
    publish(p, C)
    p.end('native_builtin_result', result, bits, tag)
    p.at(miss).end('native_builtin_fallback', function, *receiver, argc, argv, result)
    return p.build()
