"""LLVM call guards and the retained JS-frame ABI boundary."""
from invocation import kind


def instruction(f,i,lhs):
    if i.op=='call_argv':
        count=f.assign(f.temp(),f'zext {f.typed(i.args[0])} to i64')
        bytes=f.assign(f.temp(),f'mul i64 {count}, -16')
        f.assign(lhs,f'getelementptr i8, ptr %vmsp, i64 {bytes}')
    else:
        payload,tag=f.pack(i.args[0]);n=i.result.id
        object=f.assign(f.temp(),f'icmp eq i64 {tag}, -1')
        f.out(f'br i1 {object}, label %call_object_{n}, label %call_other_{n}')
        f.lines.append(f'call_object_{n}:')
        pointer=f.assign(f.temp(),f'inttoptr i64 {payload} to ptr')
        pointer=f.gep(pointer,f.m.c['JS_ASM_OBJECT_CLASS'])
        classid=f.assign(f.temp(),f'load i16, ptr {pointer}, align 1')
        bytecode=f.assign(f.temp(),f'icmp eq i16 {classid}, {f.m.c["JS_ASM_CLASS_BYTECODE"]}')
        f.out(f'br label %call_guard_done_{n}')
        f.lines.append(f'call_other_{n}:')
        f.out(f'br label %call_guard_done_{n}')
        f.lines.append(f'call_guard_done_{n}:')
        f.assign(lhs,f'phi i1 [ {bytecode}, %call_object_{n} ], [ false, %call_other_{n} ]')


def terminal(f,t):
    function,receiver,argc,argv=t.args
    fp,ft=f.pack(function);rp,rt=f.pack(receiver)
    count=f.assign(f.temp(),f'zext {f.typed(argc)} to i64')
    address=f.assign(f.temp(),f'ptrtoint {f.typed(argv)} to i64')
    target='qjs_bc_invoke_'+('fast_' if t.attrs['fast'] else 'slow_')+f.spec.name
    f.terminal('invocation',['b '+f.m.symbol(target)],[('x1',fp),('x2',ft),('x3',rp),('x4',rt),('x5',count),('x6',address)])


def bridges(export,cached):
    text=[]
    from invocation import invocation_operations
    for op in invocation_operations():
        if op.name=='call_constructor':
            from constructor_frame import bridges as constructor_bridges
            text.append(constructor_bridges(export));continue
        mode=op.name;method='method' in mode;tail=mode.startswith('tail')
        resume='Lhc_invoke_resume_'+mode;slow='Lhc_invoke_C_'+mode
        text.append(export('qjs_bc_invoke_fast_'+mode))
        text.append('    stp x5, x6, [x19, #JS_ASM_SCRATCH]\n')
        text.append('    adr x16, '+slow+'\n    bl Ljs_call_enter\n'+resume+':\n    cmp x1, #6\n    b.eq Lexception\n')
        if tail:
            text.append('    stp x0, x1, [x19, #JS_ASM_RESULT]\n    mov w0, #JS_ASM_DONE\n    b Lexit\n')
        else:
            slots=2 if method else 1
            text.append('    stp x0, x1, [x19, #(JS_ASM_SCRATCH + 16)]\n    ldp x2, x1, [x19, #JS_ASM_SCRATCH]\n')
            text.append(f'    sub x1, x1, #{slots*16}\n    add w2, w2, #{slots}\n    RELEASE_RANGE\n')
            text.append(f'    ldr x21, [x19, #(JS_ASM_SCRATCH + 8)]\n    sub x21, x21, #{slots*16}\n')
            text.append('    ldp x0, x1, [x19, #(JS_ASM_SCRATCH + 16)]\n    stp x0, x1, [x21], #16\n    NEXT\n')
        text.append(export('qjs_bc_invoke_slow_'+mode))
        text.append('    stp x5, x6, [x19, #JS_ASM_SCRATCH]\n'+slow+':\n')
        if not method:text.append('    mov w3, w5\n    mov x4, x6\n')
        text.append('    stp x20, x21, [x19, #JS_ASM_PC]\n    mov x0, x19\n')
        text.append('    CALL_C '+('js_asm_control_call_method' if method else 'js_asm_control_call')+'\n    b '+resume+'\n')
    return ''.join(text)
