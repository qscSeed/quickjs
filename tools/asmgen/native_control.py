"""Root control and post-C continuations as typed SSA programs."""
from ir import I32,I64,c
from native_ir import N,P,define,symbol

def root_programs(C):
    roles={'root_init':(P,I32),'root_action':(I32,),'root_exit':(I32,)}
    for role,args in roles.items():define(role,'return',args,'borrow root state; child/root exit selected before machine epilogue')
    out=[];p=N('root_init',C);state=p.param(0);status=p.param(1)
    b=p.load(state,C['JS_ASM_STATE_B'],P);sf=p.load(state,C['JS_ASM_STATE_SF'],P);ctx=p.load(b,C['JS_ASM_B_REALM'],P)
    from native_frame import LAYOUT as L
    p.end('native_root_commit',status,state,p.load(state,C['JS_ASM_PC'],P),p.load(state,C['JS_ASM_SP'],P),p.load(ctx,C['JS_ASM_CTX_RT'],P),ctx,
          p.load(sf,L['frame_args'],P),p.load(sf,L['frame_locals'],P),p.load(b,C['JS_ASM_B_CPOOL'],P));out.append(p.build())
    p=N('root_action',C);status=p.param(0);next_,action=p.block('next_opcode'),p.block('action');p.branch(p.compare('eq',status,c(0,I32)),next_,action)
    p.at(next_);p.dispatch(p.reg('sp'));p.at(action)
    rebase,exit_=p.block('rebase'),p.block('exit');p.branch(p.compare('eq',status,c(C['JS_ASM_REBASE'],I32)),rebase,exit_)
    p.at(rebase);state=p.reg('state');b=p.load(state,C['JS_ASM_STATE_B'],P);pc=p.load(b,C['JS_ASM_B_CODE'],P);offset=p.load(state,C['JS_ASM_JUMP_OFFSET'])
    p.end('native_root_rebase',p.address(pc,index=offset));p.at(exit_)
    state=p.reg('state');pc=p.address(p.reg('pc'),index=p.load(state,C['JS_ASM_CURSOR_DELTA']));p.end('native_root_adjust_exit',status,pc);out.append(p.build())
    p=N('root_exit',C);status=p.param(0);state=p.reg('state');parent=p.load(state,C['JS_ASM_PARENT'],P)
    child,root=p.block('child_return'),p.block('root_return');p.branch(p.compare('ne',parent,c(0,P)),child,root)
    p.at(child);p.jump_native('frame_return_start');p.at(root);p.store(state,C['JS_ASM_PC'],p.reg('pc'));p.store(state,C['JS_ASM_SP'],p.reg('sp'));p.end('native_root_epilogue',status);out.append(p.build())
    return out

def arithmetic(op,C):
    role='arith_result_'+op.name;define(role,op.name,(I32,),'C arithmetic owns coercion operands; adjust its published SP only on success')
    p=N(role,C);status=p.param(0);sp=p.load(p.reg('state'),C['JS_ASM_SP'],P);good,bad=p.block('arithmetic_done'),p.block('arithmetic_action')
    p.branch(p.compare('eq',status,c(0,I32)),good,bad);p.at(bad);p.end('native_action_sp',status,sp)
    p.at(good);p.dispatch(p.address(sp,16*(op.physical_push-op.pop)));return p.build()

def verify_terminal(p,b,t,fail):
    expected={'native_root_commit':(I32,)+(P,)*8,'native_root_rebase':(P,),
              'native_root_adjust_exit':(I32,P),'native_root_epilogue':(I32,), 'native_action_sp':(I32,P),'native_flow_commit':(P,P),'native_flow_poll':(P,P)}
    if t.op not in expected or tuple(v.type for v in t.args)!=expected[t.op]:fail(b,'invalid root/action terminal ABI')
    role={'native_root_commit':'root_init','native_root_rebase':'root_action','native_root_adjust_exit':'root_action','native_root_epilogue':'root_exit'}.get(t.op)
    if role and p.spec.service!=role:fail(b,'root ABI differs from declared phase')
    if t.op in ('native_flow_commit','native_flow_poll') and not p.spec.service.startswith('flow_destroyed_'):fail(b,'branch commit requires a consumed-condition phase')

def terminal(f,t):
    from native_backend import bindings
    regs=bindings(f,t.args);op=t.op
    if op=='native_root_commit':
        f.terminal(op,['mov x19, x1','mov x20, x2','mov x21, x3','mov x24, x4','mov x28, x5','mov x26, x6','mov x25, x7','mov x27, x8','b '+f.m.symbol('qjs_bc_native_root_tables')],regs)
    elif op=='native_root_rebase':
        f.terminal(op,['mov x20, x0',*(['b '+f.m.symbol('qjs_bc_native_next')] if f.m.trace else ['ldrb w9, [x20], #1','ldr x9, [x22, w9, uxtw #3]','br x9'])],regs)
    elif op=='native_root_adjust_exit':f.terminal(op,['mov x20, x1','b '+f.m.symbol(symbol('root_exit'))],regs)
    elif op=='native_root_epilogue':f.terminal(op,['b '+f.m.symbol('qjs_bc_native_root_epilogue')],regs)
    elif op=='native_action_sp':f.terminal(op,['mov x21, x1','b '+f.m.symbol('qjs_bc_native_action')],regs)
    elif op in ('native_flow_commit','native_flow_poll'):
        code=['mov x20, x10','mov x21, x11']
        if op=='native_flow_poll':code+=['b '+f.m.symbol('qjs_bc_poll_plain_'+f.spec.name)]
        elif f.m.trace:code+=['b '+f.m.symbol('qjs_bc_trace_'+f.spec.name)]
        else:code+=['ldrb w9, [x20], #1','ldr x9, [x22, w9, uxtw #3]','br x9']
        f.terminal(op,code,[('x10',regs[0][1]),('x11',regs[1][1])])
    else:raise ValueError('unknown root terminal '+op)


def audit_boundary(function,exit):
    op=exit['kind'];role=function.get('native_role');inst=exit['instructions'];expected=None
    prefix='_' if inst[-1].split()[-1].startswith('_') else ''
    if op=='native_root_commit':
        if role!='root_init':raise ValueError('invalid root initialization role')
        expected=['mov x19, x1','mov x20, x2','mov x21, x3','mov x24, x4','mov x28, x5','mov x26, x6','mov x25, x7','mov x27, x8','b '+prefix+'qjs_bc_native_root_tables']
    elif op=='native_root_rebase':
        if role!='root_action':raise ValueError('invalid root rebase role')
        expected=['mov x20, x0','ldrb w9, [x20], #1','ldr x9, [x22, w9, uxtw #3]','br x9']
        if inst[-1].startswith(('b qjs_bc_native_next','b _qjs_bc_native_next')):expected=['mov x20, x0','b '+prefix+'qjs_bc_native_next']
    elif op=='native_root_adjust_exit':
        if role!='root_action':raise ValueError('invalid root adjustment role')
        expected=['mov x20, x1','b '+prefix+symbol('root_exit')]
    elif op=='native_root_epilogue':
        if role!='root_exit':raise ValueError('invalid root epilogue role')
        expected=['b '+prefix+'qjs_bc_native_root_epilogue']
    if expected is not None and inst!=expected:raise ValueError('invalid canonical root boundary')


def flow_programs(op,C,cached):
    out=[]
    for mode in (('plain','cached') if cached and not op.pop else ('plain',)):
        role='poll_result_'+mode+'_'+op.name;define(role,op.name,(I32,),'materialized cached top survives interrupt C entry')
        p=N(role,C);status=p.param(0);sp=p.load(p.reg('state'),C['JS_ASM_SP'],P);ok,bad=p.block('poll_next'),p.block('poll_action')
        p.branch(p.compare('eq',status,c(0,I32)),ok,bad);p.at(bad);p.end('native_action_sp',status,sp)
        p.at(ok);p.dispatch(sp,p.value(sp,-16) if mode=='cached' else None);out.append(p.build())
    if op.pop:
        role='flow_destroyed_'+op.name;define(role,op.name,(I64,),'condition consumed before C destruction; chosen displacement protected')
        p=N(role,C);offset=p.param(0);ctx=p.reg('context');old=p.load(ctx,C['JS_ASM_CTX_INTERRUPT'],I32)
        p.store(ctx,C['JS_ASM_CTX_INTERRUPT'],p.binary('sub',old,c(1,I32)))
        pc=p.address(p.reg('pc'),index=offset);sp=p.reg('sp');hot,cold=p.block('branch_dispatch'),p.block('interrupt_poll')
        p.branch(p.compare('sgt',old,c(1,I32)),hot,cold)
        p.at(hot);p.end('native_flow_commit',pc,sp);p.at(cold);p.end('native_flow_poll',pc,sp);out.append(p.build())
    return out
