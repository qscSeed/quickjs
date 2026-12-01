"""Compose compact call guards and frame construction in one native SSA region.

Shared frame routines remain the sole algorithm definitions. Only cold exits
marshal their generic ABI; the hot region carries its facts directly in SSA.
"""
from ir import I8,I16,I32,I64,c,verify
from native_ir import N,P,define,symbol

NAMES=tuple('call'+str(n) for n in range(4))


def describe(op,C,cached):
    from native_entry import enter
    role='frame_inline_'+op.name
    define(role,op.name,(I64,I64),'borrow invocation; child owns initialized frame; explicit result continuation')
    p=N(role,C);sp=p.reg('sp');state=p.reg('state')
    if cached:p.put(sp,-16,(p.param(0),p.param(1)))
    argc=c(op.literal,I32);argv=p.address(sp,-16*op.literal);fp,ft=p.value(argv,-16)
    p.store(state,C['JS_ASM_SCRATCH'],c(op.literal));p.store(state,C['JS_ASM_SCRATCH']+8,argv)
    object_,bytecode,slow=p.block('function_object'),p.block('function_bytecode'),p.block('C_callable')
    p.branch(p.compare('eq',ft,c(-1)),object_,slow);p.at(object_)
    obj=p.cast('inttoptr',fp,P)
    cls = p.load(obj, C['JS_ASM_OBJECT_CLASS'], I16)
    from builtin_ir import supports
    if supports(op.name):
        other = p.block('other_callable')
        registered = p.block('IR_builtin')
        p.branch(p.compare('eq', cls, c(C['JS_ASM_CLASS_BYTECODE'], I16)), bytecode, other)
        p.current.terminator.attrs['call_hot'] = True
        p.at(other)
        p.branch(p.compare('eq', cls, c(C['JS_ASM_CLASS_IR_BUILTIN'], I16)), registered, slow)
        p.current.terminator.attrs['call_cold'] = True
        p.at(registered)
        slot = p.load(obj, C['JS_ASM_CFUNC_FUNCTION'], I64)
        p.end('native_inline_slow', fp, ft, c(0), c(3), argc, argv, slot)
    else:
        p.branch(p.compare('eq', cls, c(C['JS_ASM_CLASS_BYTECODE'], I16)), bytecode, slow)
    p.at(slow);p.end('native_inline_slow',fp,ft,c(0),c(3),argc,argv)
    p.at(bytecode);b=p.load(obj,C['JS_ASM_OBJECT_B'],P)
    # Link locally over the future result stub, without entering a helper.
    # The child saves this continuation in the existing native frame header.
    result=p.emit('native_inline_link',I64)
    fallback=p.emit('native_code_address',I64,target='slow')
    enter(p,C,'call',(result,fp,ft,c(0),c(3),argc,argv,fallback),b,inline=True)
    return p.build()


def add(module,original,cached):
    from backend import Function
    verify(original)
    op=original.spec;program=describe(op,module.c,cached)
    f=Function(module,program,False)
    f.name=('qjs_bc_cached_' if cached else 'qjs_asm_handler_')+op.name
    # Keep the debug linkage name consistent with the externally dispatched entry.
    module.metadata[int(f.subprogram[1:])]=module.metadata[int(f.subprogram[1:])].replace(symbol(program.spec.service),f.name)
    module.functions.append(f.lower());metadata=f.manifest()
    metadata.update(name=f.name,entry_abi='stack',continuation=False,phase='',family='invocation',
                    native_role=program.spec.service,dispatch_opcode='w9' if module.cached else 'w23',
                    native_registers=sorted({'sp' if i.attrs['bank'] in ('state','native_sp') else module.contract['registers'][i.attrs['bank']]
                                            for b in program.blocks for i in b.instructions if i.op=='native_register'}),
                    inline_frame=True,inbound_cached=cached,call_fixed_argc=op.literal,call_argv=True,
                    pop=op.pop,push=op.push,registry_push=op.push,vm_read_depth=op.pop+op.literal,
                    vm_writes=[-16,-8] if cached else [],input_effects=[e.value for e in op.input_effects],
                    entry_owners=[v.owner for v in original.inputs])
    module.manifest.append(metadata);module.source_map[f.name]=f.mapping()
