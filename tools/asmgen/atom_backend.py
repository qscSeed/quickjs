"""C ABI carrying one owned atom without adding semantic C calls."""
from frames import publish_state

from ir import JSValue,I64


def instruction(f,i,lhs):
    if i.op=='atom_nonzero':f.assign(lhs,'icmp ne i32 '+f.assign(f.temp(),'trunc i64 %entry_payload to i32')+', 0')
    else:f.assign(lhs,'trunc i64 '+('%entry_payload' if i.op=='atom_result' else '%entry_aux')+' to i32')


def bind(f,args,start=1):
    bindings=[];reg=start
    for arg in args:
        if isinstance(arg,JSValue):
            for lane in f.pack(arg):bindings.append(('x'+str(reg),lane));reg+=1
        else:
            value=f.v(arg) if arg.type==I64 else f.assign(f.temp(),f'zext {f.typed(arg)} to i64')
            bindings.append(('x'+str(reg),value));reg+=1
    return bindings


def terminal(f,t):
    if f.cached:f.store_value('%vmsp',-16,'%entry_payload','%entry_tag')
    prefix='qjs_bc_'+t.op+'_'+f.spec.name
    if t.op=='atom_property':
        bindings=bind(f,t.args[1:])+[('x8',f.assign(f.temp(),f'zext {f.typed(t.args[0])} to i64'))]
    elif t.op=='atom_free':
        atom,result=t.args
        payload,tag=f.pack(result) if isinstance(result,JSValue) else (f.assign(f.temp(),f'sext {f.typed(result)} to i64'),'0')
        bindings=[('x0',payload),('x1',tag),('x6',f.assign(f.temp(),f'zext {f.typed(atom)} to i64'))]
    else:bindings=bind(f,t.args)
    f.terminal('atom_resource',['b '+f.m.symbol(prefix)],bindings)


def bridges(op,export,symbol):
    from service_plans import PLANS
    plan=PLANS[op.name];text=[]
    def entry(role):text.append(export('qjs_bc_'+role+'_'+op.name))
    def sync(stack_bytes=0):text.append(publish_state(stack_bytes))
    entry('atom_convert');sync();text.append('    CALL_C js_asm_rt_atom\n    b '+symbol('qjs_bc_resume_atom_'+op.name)+'\n')
    entry('atom_property');text.append('    str x8, [sp, #-16]!\n');sync(16)
    text.append('    CALL_C '+plan.symbol+'\n    ldr x2, [sp], #16\n    b '+symbol('qjs_bc_resume_property_'+op.name)+'\n')
    entry('atom_free');text.append('    stp x0, x1, [sp, #-16]!\n    mov w1, w6\n');sync(16)
    text.append('    CALL_C js_asm_rt_free_atom\n    ldp x0, x1, [sp], #16\n    b '+symbol('qjs_bc_resume_service_'+op.name)+'\n')
    entry('atom_raise');text.append('    b '+symbol('qjs_bc_raise')+'\n')
    if plan.object_guard is not None:
        entry('atom_guard_error');sync();text.append('    CALL_C '+plan.guard_error+'\n    b '+symbol('qjs_bc_raise')+'\n')
    if plan.alternate_symbol:
        entry('atom_alternate');sync();text.append('    CALL_C '+plan.alternate_symbol+'\n    b '+symbol('qjs_bc_resume_service_'+op.name)+'\n')
    return ''.join(text)
