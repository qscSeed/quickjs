"""Bytecode invocation preparation; native frame entry/return stays shared."""
from operations import Operation
from ir import Builder,JSValue,FrameRoot,I1,I8,I16,I32,I64,SLOT,c


CALLS=('call','tail_call','call_method','tail_call_method','call0','call1','call2','call3','call_constructor')


def invocation_operations():
    return [Operation(n,'invocation',2 if 'method' in n or n=='call_constructor' else 1,push_count=0 if n.startswith('tail') else 1,
                      decoder=None if n[-1].isdigit() else 'u16',literal=int(n[-1]) if n[-1].isdigit() else 0) for n in CALLS]


def kind(spec):return 'constructor' if spec.name=='call_constructor' else ('tail_' if spec.name.startswith('tail') else '')+('method' if 'method' in spec.name else 'call')


def describe_invocation(spec, C):
    g=Builder(spec)
    argc=g.decode('u16') if spec.decoder else c(spec.literal,I32)
    argv=g.emit('call_argv',SLOT,argc)
    g.borrow_roots.add(FrameRoot('invocation').owner)
    function=g.load_value(g.address(argv,c(0),offset=-32 if spec.name=='call_constructor' else -16,kind=SLOT),FrameRoot('invocation'))
    receiver=(g.load_value(g.address(argv,c(0),offset=-16 if spec.name=='call_constructor' else -32,kind=SLOT),FrameRoot('invocation'))
              if 'method' in spec.name or spec.name=='call_constructor' else g.immediate(c(0),3))
    from builtin_ir import supports
    fast, slow = g.block('native_frame'), g.block('C_callable')
    if supports(spec.name):
        cls = g.emit('call_class', I16, function)
        eligible = g.compare('eq', cls, c(C['JS_ASM_CLASS_BYTECODE'], I16))
        other = g.block('other_callable')
        g.branch(eligible, fast, other)
        g.current.terminator.attrs['call_hot'] = True
        g.at(other)
        ir_builtin = g.compare('eq', cls, c(C['JS_ASM_CLASS_IR_BUILTIN'], I16))
        native = g.block('IR_builtin')
        g.branch(ir_builtin, native, slow)
        g.current.terminator.attrs['call_cold'] = True
        g.at(native)
        entry = g.emit('call_entry', I64, function, ir_builtin)
        g.end('invoke', function, receiver, argc, argv, entry)
    else:
        eligible = g.emit('call_is_bytecode', I1, function)
        g.branch(eligible, fast, slow)
    g.at(fast).end('invoke', function, receiver, argc, argv, fast=True, proof=eligible)
    g.at(slow).end('invoke', function, receiver, argc, argv, fast=False)
    return g.build()


def verify_instruction(program,b,i,fail):
    if i.op=='call_argv':
        if program.spec.family!='invocation' or len(i.args)!=1 or i.args[0].type!=I32 or i.result.type!=SLOT:fail(b,'invocation argv requires a decoded argument count')
    else:
        function = i.args[0] if i.args else None
        expected = {'call_class': I16, 'call_entry': I64, 'call_is_bytecode': I1}[i.op]
        if (program.spec.family != 'invocation' or not isinstance(function, JSValue)
                or function.dependencies != frozenset([FrameRoot('invocation').owner])
                or i.result.type != expected or len(i.args) != (2 if i.op == 'call_entry' else 1)):
            fail(b, 'native-call guard requires its rooted function value')
        if i.op == 'call_entry':
            if not class_guard(program, b, function, i.args[1], 'JS_ASM_CLASS_IR_BUILTIN'):
                fail(b, 'registered entry requires its IR builtin class guard')


def class_guard(program, block, function, proof, constant):
    from generate import C
    definitions = {i.result: i for b in program.blocks for i in b.instructions}
    check = definitions.get(proof)
    if not check or check.op != 'compare' or check.attrs.get('predicate') != 'eq':
        return False
    cls = definitions.get(check.args[0])
    if (not cls or cls.op != 'call_class' or cls.args != (function,)
            or check.args[1] != c(C[constant], I16)):
        return False
    return any(b.terminator.op == 'branch' and b.terminator.args[0] == proof
               and b.terminator.args[1] == block for b in program.blocks)


def verify_terminal(program,b,t,fail):
    registered = len(t.args) == 5
    if program.spec.family!='invocation' or len(t.args) not in (4,5):fail(b,'undeclared invocation boundary')
    function,receiver,argc,argv=t.args[:4]
    if not isinstance(function,JSValue) or not isinstance(receiver,JSValue) or argc.type!=I32 or argv.type!=SLOT:fail(b,'invocation ABI types differ from descriptor')
    definitions={i.result.id:i for block in program.blocks for i in block.instructions}
    address=definitions.get(argv.id)
    if not address or address.op!='call_argv' or address.args!=(argc,):fail(b,'call must use its decoded argument span')
    if function.ownership!='borrowed' or function.dependencies!=frozenset([FrameRoot('invocation').owner]):fail(b,'call function must remain rooted')
    if registered:
        entry = definitions.get(t.args[4].id)
        if not entry or entry.op != 'call_entry' or entry.args[0] != function or 'fast' in t.attrs:
            fail(b,'registered entry must belong to the rooted callee')
    if t.attrs.get('fast'):
        proof=t.attrs.get('proof');check=definitions.get(proof.id) if proof else None
        if not check or not ((check.op == 'call_is_bytecode' and check.args == (function,))
                or class_guard(program, b, function, proof, 'JS_ASM_CLASS_BYTECODE')):
            fail(b, 'native frame entry requires its function guard')
        edges=[block.terminator for block in program.blocks if block.terminator.op=='branch' and block.terminator.args[0]==proof and block.terminator.args[1]==b]
        if len(edges)!=1:fail(b,'native frame entry must be dominated by the bytecode guard')
