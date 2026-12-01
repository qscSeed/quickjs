"""LLVM call guards and the retained JS-frame ABI boundary."""
from frames import publish_state

from invocation import kind


def instruction(f,i,lhs):
    if i.op=='call_argv':
        count=f.assign(f.temp(),f'zext {f.typed(i.args[0])} to i64')
        bytes=f.assign(f.temp(),f'mul i64 {count}, -16')
        f.assign(lhs,f'getelementptr i8, ptr %vmsp, i64 {bytes}')
    elif i.op == 'call_entry':
        payload, _ = f.pack(i.args[0])
        obj = f.assign(f.temp(), f'inttoptr i64 {payload} to ptr')
        pointer = f.gep(obj, f.m.c['JS_ASM_CFUNC_IR_ENTRY'])
        f.assign(lhs, f'load i8, ptr {pointer}, align 1')
    else:
        payload, tag = f.pack(i.args[0])
        n = i.result.id
        object_ = f.assign(f.temp(), f'icmp eq i64 {tag}, -1')
        md = f.m.md('!{!"branch_weights", i32 99, i32 1}') if i.op == 'call_class' else None
        annotation = ', !prof '+md if md else ''
        f.out(f'br i1 {object_}, label %call_object_{n}, label %call_other_{n}'+annotation)
        f.lines.append(f'call_object_{n}:')
        obj = f.assign(f.temp(), f'inttoptr i64 {payload} to ptr')
        pointer = f.gep(obj, f.m.c['JS_ASM_OBJECT_CLASS'])
        cls = f.assign(f.temp(), f'load i16, ptr {pointer}, align 1')
        entry, typ, other = cls, 'i16', '0'
        if i.op == 'call_is_bytecode':
            entry = f.assign(f.temp(), f'icmp eq i16 {cls}, {f.m.c["JS_ASM_CLASS_BYTECODE"]}')
            typ, other = 'i1', 'false'
        f.out(f'br label %call_guard_done_{n}')
        f.lines.append(f'call_other_{n}:')
        f.out(f'br label %call_guard_done_{n}')
        f.lines.append(f'call_guard_done_{n}:')
        f.assign(lhs, f'phi {typ} [ {entry}, %call_object_{n} ], [ {other}, %call_other_{n} ]')


def terminal(f,t):
    function,receiver,argc,argv=t.args[:4]
    fp,ft=f.pack(function);rp,rt=f.pack(receiver)
    count=f.assign(f.temp(),f'zext {f.typed(argc)} to i64')
    address=f.assign(f.temp(),f'ptrtoint {f.typed(argv)} to i64')
    regs = [('x1',fp),('x2',ft),('x3',rp),('x4',rt),('x5',count),('x6',address)]
    if len(t.args) == 5:
        regs.append(('x7', f.assign(f.temp(), f'zext {f.typed(t.args[4])} to i64')))
        route = 'entry_'
    else:
        route = 'fast_' if t.attrs['fast'] else 'slow_'
    f.terminal('invocation', ['b '+f.m.symbol('qjs_bc_invoke_'+route+f.spec.name)], regs)


def bridges(export,cached,inline_compact=False):
    text=[]
    from invocation import invocation_operations
    from builtin_ir import BUILTINS, supports
    from native_ir import symbol as native_symbol
    # Threaded entry slots are local branches, so the table needs no pointer
    # relocations. Guard against the assembler and registration order drifting.
    text.append('Lhc_builtin_entries:\n    br x0\n')
    for slot, (name, _, _) in enumerate(BUILTINS, 1):
        text.append(f'.if JS_ASM_BUILTIN_{name} != {slot}\n.error "builtin entry slot"\n.endif\n')
        text.append('    b C_SYMBOL('+native_symbol('builtin_'+name.lower())+')\n')
    for op in invocation_operations():
        if op.name=='call_constructor':
            from constructor_frame import bridges as constructor_bridges
            text.append(constructor_bridges(export));continue
        mode=op.name;method='method' in mode;tail=mode.startswith('tail')
        resume='Lhc_invoke_resume_'+mode;slow='Lhc_invoke_C_'+mode
        from native_invocation import NAMES
        inlined = inline_compact and mode in NAMES
        save_args = '    stp x5, x6, [sp, #JS_ASM_SCRATCH]\n'
        result = 'C_SYMBOL('+native_symbol('invoke_result_'+mode)+')'
        if not inlined:
            text.append(export('qjs_bc_invoke_fast_'+mode) + save_args)
            text.append('Lhc_invoke_JS_'+mode+':\n    adr x16, '+slow+'\n    bl Ljs_call_enter\n')
        text.append(resume+':\n    b '+result+'\n')
        if supports(mode):
            reload = 'Lhc_builtin_reload_'+mode
            text.append(export('qjs_bc_invoke_entry_'+mode) + save_args)
            text.append('    adr x8, Lhc_builtin_entries\n    add x8, x8, x7, lsl #2\n')
            text.append('    adr x0, '+reload+'\n    adr x7, '+resume+'\n    br x8\n')
            text.append(reload+':\n    ldp x5, x6, [sp, #JS_ASM_SCRATCH]\n    ldp x1, x2, [x6, #-16]\n')
            if method:
                text.append('    ldp x3, x4, [x6, #-32]\n')
            text.append('    b '+slow+'\n')
        text.append(export('qjs_bc_invoke_slow_'+mode) + save_args)
        text.append(slow+':\n')
        if not method:text.append('    mov w3, w5\n    mov x4, x6\n')
        text.append(publish_state())
        target='C_SYMBOL('+native_symbol('invoke_result_'+mode)+')' if inlined else resume
        text.append('    CALL_C '+('js_asm_control_call_method' if method else 'js_asm_control_call')+'\n    b '+target+'\n')
    return ''.join(text)
