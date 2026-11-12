"""Explicit binding result/index ABI and fixed semantic-service bridges."""
from ir import JSValue


def instruction(f,i,lhs):
    if i.op=='binding_slot':f.assign(lhs,'inttoptr i64 %entry_payload to ptr')
    elif i.op=='binding_flags':f.assign(lhs,'add i64 %entry_tag, 0')
    else:
        # The fixed two-byte operand is immutable and x20 is preserved across
        # C. Read it only in a block that actually calls another service.
        f.assign(lhs,'call i32 asm sideeffect "ldurh ${0:w}, [x20, #-2]", "={x1},~{memory}"()')


def terminal(f,t):
    if t.op=='binding_call':
        if f.cached and f.spec.pop:f.store_value('%vmsp',-16,'%entry_payload','%entry_tag')
        idx=f.assign(f.temp(),f'zext {f.typed(t.args[0])} to i64');bindings=[('x1',idx)]
        if len(t.args)>1:
            arg=t.args[1]
            if isinstance(arg,JSValue):
                payload,tag=f.pack(arg);bindings += [('x2',payload),('x3',tag)]
            else:bindings.append(('x2',f.assign(f.temp(),f'zext {f.typed(arg)} to i64')))
        f.terminal('binding_service',['b '+f.m.symbol('qjs_bc_binding_'+t.attrs['role']+'_'+f.spec.name)],bindings)
    elif t.op=='binding_raise':f.terminal('exception',['b '+f.m.symbol('qjs_bc_raise')])
    else:
        failed=f.assign(f.temp(),f'icmp slt {f.typed(t.args[0])}, 0')
        f.out(f'br i1 {failed}, label %set_failed, label %set_ok')
        f.lines.append('set_failed:')
        f.terminal('exception',['sub x21, x21, #16','b '+f.m.symbol('qjs_bc_raise')])
        f.lines.append('set_ok:');f.dispatch(-16)


def bridges(op,export,symbol):
    from bindings_ir import phases,ERRORS
    text=[]
    for role in (*phases(op),*ERRORS):
        text.append(export('qjs_bc_binding_'+role+'_'+op.name))
        text.append('    stp x20, x21, [x27, #JS_ASM_PC]\n    mov x0, x27\n')
        service={'get':'global_get','has':'global_has','set':'global_set'}.get(role,role)
        text.append('    CALL_C js_asm_binding_'+service+'\n')
        if role in ERRORS:text.append('    b '+symbol('qjs_bc_raise')+'\n')
        else:
            text.append('    b '+symbol('qjs_bc_resume_binding_'+role+'_'+op.name)+'\n')
    return ''.join(text)
