"""LLVM lowering and narrow fixed-register/stack/C ABI terminals."""
from frames import publish_state

from ir import I1,I8,I16,I32,I64,Pointer
from native_ir import P,ROLES,SERVICES,symbol

def signature():return ', '.join(f'i64 %native{i}' for i in range(8))

def instruction(f,i,lhs):
    op,a=i.op,i.args
    if op=='native_parameter':
        value='%native'+str(i.attrs['index']);t=i.result.type
        f.assign(lhs,f'inttoptr i64 {value} to ptr' if t==P else f'trunc i64 {value} to {t.value}' if t!=I64 else f'add i64 {value}, 0')
    elif op=='native_ic_holder':
        f.assign(lhs,f'load ptr, ptr {f.gep(f.v(a[0]),f.m.c["JS_ASM_IC_CELL_HOLDER"])}, align 8')
    elif op=='native_code_address':
        name='qjs_bc_invoke_slow_'+f.spec.name
        if not hasattr(f.m,'code_addresses'):f.m.code_addresses=set()
        f.m.code_addresses.add(name)
        f.assign(lhs,f'ptrtoint ptr @{name} to i64')
    elif op=='native_inline_link':
        label=f.m.symbol(f'qjs_bc_exit_{f.name}_{len(f.exits)}__');emitted=label+'${:uid}'
        directives=[f'.globl {emitted}',f'.private_extern {emitted}' if f.m.apple else f'.hidden {emitted}']
        if f.m.apple:directives.append(f'.alt_entry {emitted}')
        instructions=['bl .+8','b '+f.m.symbol(symbol('invoke_result_'+f.spec.name)),'mov x0, x30']
        template='\\0A'.join(directives+[emitted+':']+instructions)
        f.assign(lhs,f'call i64 asm sideeffect "{template}", "={{x0}},~{{x30}},~{{memory}}"()')
        f.exits.append({'symbol':label,'kind':'native_inline_link','instructions':instructions,'bindings':['x0']})
    elif op=='native_frame_inline_allocate':
        label=f.m.symbol(f'qjs_bc_exit_{f.name}_{len(f.exits)}__');emitted=label+'${:uid}'
        directives=[f'.globl {emitted}',f'.private_extern {emitted}' if f.m.apple else f'.hidden {emitted}']
        if f.m.apple:directives.append(f'.alt_entry {emitted}')
        instructions=['mov sp, x8'];template='\\0A'.join(directives+[emitted+':']+instructions)
        address=f.assign(f.temp(),f'ptrtoint {f.typed(a[0])} to i64')
        child=f.assign(f.temp(),f'call i64 asm sideeffect "{template}", "={{x8}},{{x8}},~{{memory}}"(i64 {address})')
        f.assign(lhs,f'inttoptr i64 {child} to ptr')
        f.exits.append({'symbol':label,'kind':'native_frame_inline_allocate','instructions':instructions,'bindings':['x8']})
    elif op=='native_register':
        bank=i.attrs['bank']
        if bank=='state':
            f.assign(lhs,f'getelementptr i8, ptr {f.state_base}, i64 0');return
        if bank=='native_sp' and f.spec.service.startswith('frame_inline_call'):
            f.assign(lhs,f'getelementptr i8, ptr {f.state_base}, i64 0');return
        reg='sp' if bank=='native_sp' else f.m.contract['registers'][bank]
        bits=f.native_banks.get(bank)
        if bits is None:
            if bank=='native_sp':
                md=f.m.md('!{!"sp"}')
                bits=f.assign(f.temp(),f'call i64 @llvm.read_register.i64(metadata {md})')
            else:bits=f.assign(f.temp(),f'call i64 asm "mov $0, {reg}", "=r"()')
        f.assign(lhs,f'inttoptr i64 {bits} to ptr')
    elif op=='native_interrupt_tick':
        hot=f.interrupt_tick(f.v(a[0]));f.assign(lhs,f'or i1 {hot}, false')
    elif op=='native_store':
        f.out(f'store {f.typed(a[1])}, ptr {f.v(a[0])}, align {1 if a[1].type==I8 else 2 if a[1].type==I16 else 4 if a[1].type==I32 else 8}')
        f.assign(lhs,'or i1 true, false')
    else:
        payload,tag=map(f.v,a);n=i.result.id;ref=f.assign(f.temp(),f'icmp slt i64 {tag}, 0')
        f.out(f'br i1 {ref}, label %native_ref_{n}, label %native_rc_done_{n}');f.lines.append(f'native_ref_{n}:')
        ptr=f.assign(f.temp(),f'inttoptr i64 {payload} to ptr');ptr=f.gep(ptr,-4);old=f.assign(f.temp(),f'load i32, ptr {ptr}, align 1');count=old
        # A live owned value has a valid header count; decrement cannot
        # underflow INT_MIN. Zero/negative GC cleanup counts remain supported.
        count=f.assign(f.temp(),f'{"add" if op=="native_retain" else "sub nsw"} i32 {count}, 1');f.out(f'store i32 {count}, ptr {ptr}, align 1')
        # The successfully called object still has its caller-stack owner, so
        # its count is positive. Equality permits SUBS/STR/B.ne lowering. Keep
        # <=0 for generic releases, including zero/negative GC cleanup counts.
        compare='eq' if i.attrs.get('live_callee') else 'sle'
        dead=f.assign(f.temp(),f'icmp {compare} i32 {count}, 0') if op=='native_decref' else 'false'
        f.out(f'br label %native_rc_done_{n}');f.lines.append(f'native_rc_done_{n}:')
        f.assign(lhs,f'phi i1 [false, %{f.current_native_predecessor}], [{dead}, %native_ref_{n}]')

def bindings(f,args):
    out=[]
    for n,v in enumerate(args):
        value=f.v(v)
        if v.type==P:value=f.assign(f.temp(),f'ptrtoint ptr {value} to i64')
        elif v.type!=I64:value=f.assign(f.temp(),f'zext {f.typed(v)} to i64')
        out.append(('x'+str(n),value))
    return out

def dispatch_instructions(f,cached=False):
    if f.m.trace:return ['b '+f.m.symbol('qjs_bc_trace_'+f.spec.name)]
    opcode='w9' if f.m.cached else 'w23'
    return [f'ldrb {opcode}, [x20], #1',f'ldr x9, [{"x23" if cached else "x22"}, {opcode}, uxtw #3]','br x9']


def terminal(f,t):
    op,a=t.op,t.args
    if op=='native_service':
        f.terminal('native_C_boundary',['b '+f.m.symbol('qjs_bc_native_service_'+f.p.spec.service+'_'+str(f.p.blocks.index(f.current_native_block)))],[(f'x{i+1}',v) for i,(_,v) in enumerate(bindings(f,a))])
    elif op=='native_jump':f.terminal('native_continuation',['b '+f.m.symbol(symbol(t.attrs['target']))],bindings(f,a))
    elif op in ('native_dispatch','native_property_commit'):
        sp=bindings(f,a[:1])[0][1];regs=[('x10',sp)];inst=['mov x21, x10']
        cached=t.attrs.get('cached',False) if op=='native_dispatch' else f.m.cached
        if op=='native_property_commit':
            if cached:regs += [('x0',f.v(a[1])),('x1',f.v(a[2]))]
            else:f.store_value(f.v(a[0]),-16,f.v(a[1]),f.v(a[2]))
        elif cached:regs += [('x0',f.v(a[1])),('x1',f.v(a[2]))]
        inst+=dispatch_instructions(f,cached)
        f.terminal('native_dispatch',inst,regs)
    elif op in ('native_raise','native_raise_sp'):
        regs=bindings(f,a);inst=[]
        if a:inst=['mov x21, x0']
        f.terminal('native_exception',inst+['b '+f.m.symbol('qjs_bc_raise')],regs)
    elif op=='native_call_done':f.terminal('native_frame_done',['mov w0, #1','b '+f.m.symbol('qjs_bc_resume_native_root_exit')])
    elif op in ('native_builtin_fallback', 'native_builtin_push_grow'):
        function, receiver, tag, argc, argv, result = a
        count = f.assign(f.temp(), f'zext {f.typed(argc)} to i64')
        args = f.assign(f.temp(), f'ptrtoint {f.typed(argv)} to i64')
        regs = [('x1', f.v(function)), ('x2', '-1'), ('x3', f.v(receiver)),
                ('x4', f.v(tag)), ('x5', count), ('x6', args), ('x7', f.v(result))]
        name = f.p.spec.service.removeprefix('builtin_')
        if name == 'push_variadic':
            name = 'push'
        if name == 'char_code_at_general':
            name = 'char_code_at'
        target = 'qjs_ir_push_grow' if op=='native_builtin_push_grow' else 'qjs_ir_'+name+'_slow'
        f.terminal(op, ['b '+f.m.symbol(target)], regs)
    elif op=='native_builtin_result':
        link, bits, tag = map(f.v, a)
        f.terminal(op, ['br x7'], [('x7', link), ('x0', bits), ('x1', tag)])
    elif op in ('native_ic_fallback','native_ic_miss'):
        from keyed_ir import LOADS
        if f.spec.name in LOADS:
            f.terminal('keyed_slow',['b '+f.m.symbol('qjs_bc_slow_plain_'+f.spec.name)])
            return
        from field_backend import symbol as extended_symbol
        atom=f.assign(f.temp(),f'zext {f.typed(a[0])} to i64')
        if op=='native_ic_fallback':
            f.terminal('IR_continuation',['b '+f.m.symbol(extended_symbol(f.spec,False))],[('x2',atom)])
        else:
            from operations import operations
            spec=next(op for op in operations() if op.name==f.spec.name)
            f.terminal('ic_miss',['b '+f.m.symbol('qjs_bc_ic_miss_plain_'+f.spec.name)],
                       [('x1',atom),('x2',str(spec.pc_advance+1))])
    elif op=='native_getter_invoke':
        route='JS' if t.attrs['fast'] else 'C'
        regs=[(f'x{n+1}',v) for n,(_,v) in enumerate(bindings(f,a))]
        f.terminal('native_getter_invoke',['b '+f.m.symbol('qjs_bc_property_getter_'+route+'_'+f.spec.name)],regs)
    elif op=='native_inline_slow':
        route = 'entry_' if len(a) == 7 else 'slow_'
        regs = [(f'x{n+1}', value) for n, (_, value) in enumerate(bindings(f,a))]
        if len(a) == 7:
            regs[-1] = ('x8', regs[-1][1])
        f.terminal(op, ['b '+f.m.symbol('qjs_bc_invoke_'+route+f.spec.name)], regs)
    else:
        from native_frame import terminal as frame_terminal
        frame_terminal(f,t)

def add(module,program):
    from backend import Function
    f=Function(module,program,False);f.output_cached=False
    module.functions.append(f.lower());metadata=f.manifest();metadata['native_registers']=sorted({'sp' if i.attrs['bank'] in ('state','native_sp') else module.contract['registers'][i.attrs['bank']] for b in program.blocks for i in b.instructions if i.op=='native_register'})
    metadata['dispatch_opcode']='w9' if module.cached else 'w23'
    metadata['native_role']=program.spec.service;metadata['ownership_contract']=ROLES[program.spec.service][2]
    module.manifest.append(metadata);module.source_map[f.name]=f.mapping()

def bridges(programs,export,sym):
    out=[]
    for p in programs:
        for n,b in enumerate(p.blocks):
            t=b.terminator
            if t.op!='native_service':continue
            target,args,ctx=SERVICES[t.attrs['key']]
            out.append(export('qjs_bc_native_service_'+p.spec.service+'_'+str(n)))
            out.append(publish_state(context=ctx)+'    CALL_C '+target+'\n    b '+sym(symbol(t.attrs['resume']))+'\n')
    return ''.join(out)
