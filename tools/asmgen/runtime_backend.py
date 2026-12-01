"""Native lowering of explicit service and suspension boundaries."""
from ir import Value,JSValue,I32,I64,Pointer,c
from runtime_ir import SERVICES


def lower_terminal(f,t):
    spec=f.spec
    size=f.m.c['JS_ASM_VALUE_SIZE']
    raise_symbol=f.m.symbol('qjs_bc_raise')
    if t.op=='plan_error':
        f.terminal('error_service',['b '+f.m.symbol('qjs_bc_plan_error_'+spec.name)])
    elif t.op=='identity':
        bindings=[('x0',f.read(f.p.inputs[0],'bits')),('x1',f.read(f.p.inputs[0],'tag'))] if f.output_cached else []
        f.dispatch(0,bindings)
    elif t.op=='skip_service':
        from service_completion import complete
        if f.cached:f.store_value('%vmsp',-16,'%entry_payload','%entry_tag')
        complete(f,t.args[0])
    elif t.op=='complete_service':
        from service_completion import complete
        complete(f,t.args[0])
    elif t.op=='raise':
        f.terminal('exception',['b '+raise_symbol])
    elif t.op=='guard_pass':
        f.dispatch(0,[('x0','%entry_payload'),('x1','%entry_tag')] if f.output_cached else [])
    elif t.op=='suspend':
        payload,tag=f.pack(t.args[0])
        if f.cached and spec.pop:f.store_value('%vmsp',-size,'%entry_payload','%entry_tag')
        f.terminal('suspend',[f'stp x0, x1, [sp, #{f.m.c["JS_ASM_RESULT"]}]',
                             f'mov w0, #{f.m.c["JS_ASM_GENERATOR"]}','b '+f.m.symbol('qjs_bc_resume_native_root_exit')],
                   [('x0',payload),('x1',tag)])
    elif t.op=='service':
        if f.cached and spec.pop and not f.materialize_selection:f.store_value('%vmsp',-size,'%entry_payload','%entry_tag')
        bindings=[];register=1
        for arg in t.args:
            if isinstance(arg,JSValue):
                for lane in f.pack(arg):
                    bindings.append(('x'+str(register),lane));register+=1
            else:
                value=f.v(arg)
                if isinstance(arg.type,Pointer):value=f.assign(f.temp(),f'ptrtoint {f.typed(arg)} to i64')
                elif arg.type!=I64:value=f.assign(f.temp(),f'zext {f.typed(arg)} to i64')
                bindings.append(('x'+str(register),value));register+=1
        f.terminal('service',['b '+f.m.symbol(f'qjs_bc_service_{"cached" if f.cached else "plain"}_{spec.name}')],bindings)
    elif t.op=='runtime_stack_finish':
        service=SERVICES[spec.service]
        if service.marker:
            f.out(f'call void asm sideeffect "stp xzr, $0, [x21, #{size}]", "r,~{{memory}}"(i64 5)')
        f.dispatch(service.stack_delta*size)
    elif t.op=='runtime_finish':
        # These services historically install their result (including the
        # exception sentinel) before unwinding, unlike check-before-push APIs.
        payload,tag=f.pack(t.args[0]);delta=size*(spec.physical_push-spec.pop)
        failure=f.assign(f.temp(),f'icmp eq i64 {tag}, 6')
        f.out(f'br i1 {failure}, label %service_failed, label %service_done')
        f.lines.append('service_failed:')
        f.store_value('%vmsp',delta-size,payload,tag)
        instructions=[f'add x21, x21, #{delta}'] if delta else []
        f.terminal('exception',instructions+['b '+raise_symbol])
        f.lines.append('service_done:')
        f.next(t.args[0])
