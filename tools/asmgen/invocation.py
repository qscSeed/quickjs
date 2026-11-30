"""Bytecode invocation preparation; native frame entry/return stays shared."""
from operations import Operation
from ir import Builder,JSValue,FrameRoot,I1,I8,I32,I64,SLOT,c


CALLS=('call','tail_call','call_method','tail_call_method','call0','call1','call2','call3','call_constructor')


def invocation_operations():
    return [Operation(n,'invocation',2 if 'method' in n or n=='call_constructor' else 1,push_count=0 if n.startswith('tail') else 1,
                      decoder=None if n[-1].isdigit() else 'u16',literal=int(n[-1]) if n[-1].isdigit() else 0) for n in CALLS]


def kind(spec):return 'constructor' if spec.name=='call_constructor' else ('tail_' if spec.name.startswith('tail') else '')+('method' if 'method' in spec.name else 'call')


def describe_invocation(spec):
    g=Builder(spec)
    argc=g.decode('u16') if spec.decoder else c(spec.literal,I32)
    argv=g.emit('call_argv',SLOT,argc)
    g.borrow_roots.add(FrameRoot('invocation').owner)
    function=g.load_value(g.address(argv,c(0),offset=-32 if spec.name=='call_constructor' else -16,kind=SLOT),FrameRoot('invocation'))
    receiver=(g.load_value(g.address(argv,c(0),offset=-16 if spec.name=='call_constructor' else -32,kind=SLOT),FrameRoot('invocation'))
              if 'method' in spec.name or spec.name=='call_constructor' else g.immediate(c(0),3))
    from builtin_ir import supports
    if supports(spec.name):
        entry = g.emit('call_entry', I8, function)
        g.end('invoke', function, receiver, argc, argv, entry)
        return g.build()
    eligible=g.emit('call_is_bytecode',I1,function)
    fast,slow=g.block('native_frame'),g.block('C_callable')
    g.branch(eligible,fast,slow)
    g.at(fast).end('invoke',function,receiver,argc,argv,fast=True,proof=eligible)
    g.at(slow).end('invoke',function,receiver,argc,argv,fast=False)
    return g.build()


def verify_instruction(program,b,i,fail):
    if i.op=='call_argv':
        if program.spec.family!='invocation' or len(i.args)!=1 or i.args[0].type!=I32 or i.result.type!=SLOT:fail(b,'invocation argv requires a decoded argument count')
    else:
        if program.spec.family!='invocation' or len(i.args)!=1 or not isinstance(i.args[0],JSValue) or i.args[0].dependencies!=frozenset([FrameRoot('invocation').owner]) or i.result.type!=(I8 if i.op=='call_entry' else I1):fail(b,'native-call guard requires its rooted function value')


def verify_terminal(program,b,t,fail):
    from builtin_ir import supports
    registered = supports(program.spec.name)
    if program.spec.family!='invocation' or len(t.args)!=(5 if registered else 4):fail(b,'undeclared invocation boundary')
    function,receiver,argc,argv=t.args[:4]
    if not isinstance(function,JSValue) or not isinstance(receiver,JSValue) or argc.type!=I32 or argv.type!=SLOT:fail(b,'invocation ABI types differ from descriptor')
    definitions={i.result.id:i for block in program.blocks for i in block.instructions}
    address=definitions.get(argv.id)
    if not address or address.op!='call_argv' or address.args!=(argc,):fail(b,'call must use its decoded argument span')
    if function.ownership!='borrowed' or function.dependencies!=frozenset([FrameRoot('invocation').owner]):fail(b,'call function must remain rooted')
    if registered:
        entry = definitions.get(t.args[4].id)
        if not entry or entry.op != 'call_entry' or entry.args != (function,) or 'fast' in t.attrs:
            fail(b,'registered entry must belong to the rooted callee')
    if t.attrs.get('fast'):
        proof=t.attrs.get('proof');check=definitions.get(proof.id) if proof else None
        if not check or check.op!='call_is_bytecode' or check.args!=(function,):fail(b,'native frame entry requires its function guard')
        edges=[block.terminator for block in program.blocks if block.terminator.op=='branch' and block.terminator.args[0]==proof and block.terminator.args[1]==b]
        if len(edges)!=1:fail(b,'native frame entry must be dominated by the bytecode guard')
