"""Generate release CFGs and ABI continuations for multi-owner completions."""
from ir import JSValue,InputEffect
from service_plans import PLANS


def complete(f,result):
    region=f.temp()[1:]
    plan=PLANS[f.spec.name]
    size=f.m.c['JS_ASM_VALUE_SIZE']
    # Each continuation begins after exactly the owners declared in its stage
    # have died; the native read audit rejects even a reload of those cells.
    for index in range(f.p.release_stage,len(plan.release)):
        slot=plan.release[index]
        operand=f.p.inputs[slot]
        payload=f.read(operand,'bits');tag=f.read(operand,'tag')
        ref=f.assign(f.temp(),f'icmp slt i64 {tag}, 0')
        f.out(f'br i1 {ref}, label %{region}_release_{index}, label %{region}_released_{index}')
        f.lines.append(f'{region}_release_{index}:')
        pointer=f.assign(f.temp(),f'inttoptr i64 {payload} to ptr')
        counter=f.gep(pointer,f.m.c['JS_ASM_REFCOUNT'])
        count=f.assign(f.temp(),f'load i32, ptr {counter}, align 1')
        count=f.assign(f.temp(),f'sub i32 {count}, 1')
        f.out(f'store i32 {count}, ptr {counter}, align 1')
        dead=f.assign(f.temp(),f'icmp sle i32 {count}, 0')
        f.out(f'br i1 {dead}, label %{region}_destroy_{index}, label %{region}_released_{index}')
        f.lines.append(f'{region}_destroy_{index}:')
        if isinstance(result,JSValue):rp,rt=f.pack(result)
        else:rp=f.assign(f.temp(),f'sext {f.typed(result)} to i64');rt='0'
        if f.cached and plan.fast_store:f.store_value('%vmsp',-16,'%entry_payload','%entry_tag')
        f.terminal('destroy',['b '+f.m.symbol(f'qjs_bc_release{index+1}_{f.spec.name}')],
                   [('x0',rp),('x1',rt),('x4',payload),('x5',tag)])
        f.lines.append(f'{region}_released_{index}:')
    delta=size*(plan.push-plan.pop)
    value_result=plan.result in ('value','bool')
    payload,tag=f.pack(result) if plan.result=='value' else (f.assign(f.temp(),f'zext {f.typed(result)} to i64'),'1') if plan.result=='bool' else (None,None)
    if plan.error_after and plan.result!='void':
        failure=f.assign(f.temp(),f'icmp eq i64 {tag}, 6' if plan.result=='value' else f'icmp slt {f.typed(result)}, 0')
        f.out(f'br i1 {failure}, label %{region}_failed, label %{region}_done')
        f.lines.append(region+'_failed:')
        if value_result:f.store_value('%vmsp',delta-size,payload,tag)
        instructions=[f'{"add" if delta>0 else "sub"} x21, x21, #{abs(delta)}'] if delta else []
        f.terminal('exception',instructions+['b '+f.m.symbol('qjs_bc_raise')])
        f.lines.append(region+'_done:')
    if value_result:
        if plan.result=='bool':
            from ir import I1
            boolean=f.assign(f.temp(),f'icmp ne {f.typed(result)}, 0')
            from ir import Value
            # Native completion emits the standard two-word boolean value.
            payload=f.assign(f.temp(),f'zext i1 {boolean} to i64')
        if f.output_cached:f.dispatch(delta,[('x0',payload),('x1',tag)])
        else:
            f.store_value('%vmsp',delta-size,payload,tag)
            f.dispatch(delta)
    else:f.dispatch(delta)
