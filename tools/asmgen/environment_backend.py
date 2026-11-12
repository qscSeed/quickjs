"""Read-only VM state slots and typed environment C ABI boundaries."""
from ir import STATE_SLOTS
from environment_ir import SERVICES,PHASES


def instruction(f,i,lhs):
    if i.op=='state_slot':
        offset=f.m.c[STATE_SLOTS[i.attrs['field']]]
        bits=f.assign(f.temp(),f'call i64 asm sideeffect "add $0, x27, #{offset}", "=r,~{{memory}}"()')
        f.assign(lhs,f'inttoptr i64 {bits} to ptr')
    else:f.assign(lhs,'inttoptr i64 %entry_payload to ptr')


def terminal(f,t):
    if t.op=='environment_raise':f.terminal('exception',['b '+f.m.symbol('qjs_bc_raise')])
    elif t.op=='environment_finish':
        from runtime_backend import lower_terminal
        # Same publish-before-error ABI as special-object's original caller.
        from ir import Terminator
        lower_terminal(f,Terminator('runtime_finish',t.args,{},t.source))
    else:
        bindings=[]
        if t.args:
            payload,tag=f.pack(t.args[0]);bindings=[('x1',payload),('x2',tag)]
        f.terminal('environment_service',['b '+f.m.symbol('qjs_bc_environment_'+t.attrs['role']+'_'+f.spec.name)],bindings)


def bridges(op,export,symbol):
    text=[]
    for phase in (*PHASES[op.name],*(['bad'] if op.name=='special_object' else [])):
        text.append(export('qjs_bc_environment_'+phase+'_'+op.name))
        text.append('    stp x20, x21, [x27, #JS_ASM_PC]\n    mov x0, x27\n    CALL_C '+SERVICES[phase]+'\n')
        text.append('    brk #1\n' if phase=='bad' else '    b '+symbol('qjs_bc_resume_environment_'+phase+'_'+op.name)+'\n')
    return ''.join(text)
