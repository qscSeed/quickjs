"""Native JS frame sizing/initialization as SSA, sharing call/constructor logic."""
from frames import state_argument

from ir import I1,I8,I16,I32,I64,c
from native_ir import N,P,define,symbol
from native_frame import LAYOUT as L

PARAMS=(I64,I64,I64,I64,I64,I32,P,I64)

def publish(p,C):
    state=p.reg('state');pc=p.reg('pc');p.store(state,C['JS_ASM_PC'],pc);p.store(state,C['JS_ASM_SP'],p.reg('sp'))
    p.store(p.load(state,C['JS_ASM_STATE_SF'],P),L['frame_pc'],pc)

def fill(p,start,end,width,value):
    before=p.current;loop=p.block('initialize_slots');body=p.block('initialize_slot');done=p.block('slots_initialized')
    p.jump(loop);p.at(loop);cursor=p.merge(P,[(start,before)]);p.branch(p.compare('ult',cursor,end),body,done)
    p.at(body)
    if isinstance(value,tuple):p.put(cursor,0,value)
    else:p.store(cursor,0,value)
    next_=p.address(cursor,width);p.jump(loop);p.add_incoming(cursor,next_,body);p.at(done)

def programs(C,kinds=('call','ctor')):
    out=[]
    for kind in kinds:
        opcode='call_constructor' if kind=='ctor' else 'call';role=lambda phase:'frame_'+phase+'_'+kind
        for phase,params in [('enter',PARAMS),('checked',PARAMS),('poll_result',(I32,I64,P)),
                             ('init', (P,I64,I64,I64,I64,I32,P,I32))]:
            define(role(phase),opcode,params,'borrow invocation; retain copied arguments; frame owns initialized value area')
        p=N(role('enter'),C);args=tuple(p.param(n) for n in range(8));b=p.load(p.cast('inttoptr',args[1],P),C['JS_ASM_OBJECT_B'],P)
        enter(p,C,kind,args,b);out.append(p.build())
        p=N(role('checked'),C);args=tuple(p.param(n) for n in range(8));b=p.load(p.cast('inttoptr',args[1],P),C['JS_ASM_OBJECT_B'],P)
        size_and_allocate(p,C,kind,args,b);out.append(p.build())
        p=N(role('poll_result'),C);status=p.param(0);work=p.param(2);ok,bad=p.block('poll_ok'),p.block('poll_exception')
        p.branch(p.compare('eq',status,c(0,I32)),ok,bad)
        p.at(bad);p.end('native_frame_poll_abort',status,p.load(work),p.load(p.reg('state'),C['JS_ASM_SP'],P),kind=kind)
        p.at(ok);args=[]
        for n,t in enumerate(PARAMS):args.append(p.load(work,n*8,t))
        p.end('native_frame_poll_resume',*args,p.load(p.reg('state'),C['JS_ASM_SP'],P),kind=kind);out.append(p.build())
        # SP already names the allocated child. Carry the still-live parent
        # pointer in lane 0 instead of reloading its just-saved stack copy.
        p=N(role('init'),C);parent,fp,ft,rp,rt,argc,argv,copy=(p.param(n) for n in range(8))
        child=p.reg('native_sp');b=p.load(p.cast('inttoptr',fp,P),C['JS_ASM_OBJECT_B'],P)
        initialize(p,C,kind,parent,fp,ft,rp,rt,argc,argv,copy,child,b);out.append(p.build())
    return out

def enter(p,C,kind,args,b,inline=False):
    ordinary,slow=p.block('ordinary_bytecode'),p.block('nonordinary');flags=p.load(b,C['JS_ASM_B_FLAGS'],I8)
    p.branch(p.compare('eq',p.binary('and',flags,c(0x30,I8)),c(0,I8)),ordinary,slow)
    p.at(slow)
    p.end('native_frame_slow',*args)
    p.at(ordinary)
    ctx=p.reg('context');tick=p.load(ctx,C['JS_ASM_CTX_INTERRUPT'],I32);hot,cold=p.block('poll_not_expired'),p.block('poll_expired')
    p.branch(p.compare('sgt',tick,c(1,I32)),hot,cold)
    p.at(cold);publish(p,C);p.end('native_frame_poll',*args,kind=kind)
    p.at(hot);p.store(ctx,C['JS_ASM_CTX_INTERRUPT'],p.binary('sub',tick,c(1,I32)))
    # Keep the no-poll path in this region, avoiding an extra hot jump.
    size_and_allocate(p,C,kind,args,b,inline=inline)

def initialize(p,C,kind,parent,fp,ft,rp,rt,argc,argv,copy,child,b,shape=None):
    sf=p.address(child,C['JS_ASM_CHILD_SF'])
    p.store(child,C['JS_ASM_PARENT'],parent);p.store(child,L['caller_context'],p.reg('context'));p.store(child,C['JS_ASM_STATE_B'],b)
    p.store(child,C['JS_ASM_STATE_SF'],sf);p.store(child,C['JS_ASM_STATE_VAR_REFS'],p.load(p.cast('inttoptr',fp,P),C['JS_ASM_OBJECT_VAR_REFS'],P))
    p.store(sf,L['frame_previous'],p.load(parent,C['JS_ASM_STATE_SF'],P));p.put(sf,L['frame_function'],(fp,ft));p.put(child,C['JS_ASM_THIS_OBJECT'],(rp,rt))
    p.put(child,C['JS_ASM_NEW_TARGET'],p.value(argv,-16) if kind=='ctor' else (c(0),c(3)))
    p.store(child,C['JS_ASM_ARGC'],p.cast('zext',argc,I64));p.store(child,C['JS_ASM_ARGV'],argv)
    p.store(sf,L['frame_arg_count'],p.choose(p.compare('ne',copy,c(0,I32)),copy,argc))
    p.store(sf,L['frame_mode'],p.cast('zext',p.load(b,C['JS_ASM_B_MODE'],I8),I32))
    start=p.address(child,C['JS_ASM_CHILD_HEADER']);has_copy,borrow=p.block('copy_arguments'),p.block('borrow_arguments');ready=p.block('arguments_ready')
    p.branch(p.compare('ne',copy,c(0,I32)),has_copy,borrow)
    p.at(borrow);p.store(sf,L['frame_args'],argv);p.store(sf,L['frame_locals'],start);p.jump(ready)
    p.at(has_copy);p.store(sf,L['frame_args'],start);before=p.current;loop,body,done=p.block('copy_loop'),p.block('copy_argument'),p.block('fill_missing')
    p.jump(loop);p.at(loop);index=p.merge(I32,[(c(0,I32),before)]);p.branch(p.compare('ult',index,argc),body,done)
    p.at(body);i64=p.cast('zext',index,I64);value=p.value(p.address(argv,index=i64,scale=16));p.put(p.address(start,index=i64,scale=16),0,value);p.retain(value)
    next_=p.binary('add',index,c(1,I32));p.jump(loop);p.add_incoming(index,next_,body);p.at(done)
    end=p.address(start,index=p.cast('zext',copy,I64),scale=16)
    fill(p,p.address(start,index=p.cast('zext',argc,I64),scale=16),end,16,(c(0),c(3)))
    p.store(sf,L['frame_locals'],end);copied=p.current;p.jump(ready);p.at(ready)
    locals_=p.merge(P,[(start,borrow),(end,copied)])
    # No C boundary occurs during initialization. Keep the selected rooted
    # buffer in SSA rather than reloading frame_args after header/RC stores.
    arguments=p.merge(P,[(argv,borrow),(start,copied)])
    count=shape['JS_ASM_B_VAR_COUNT'] if shape is not None else p.cast('zext',p.load(b,C['JS_ASM_B_VAR_COUNT'],I16),I64);stack=p.address(locals_,index=count,scale=16)
    fill(p,locals_,stack,16,(c(0),c(3)));p.store(child,C['JS_ASM_STATE_STACK_BUF'],stack)
    capacity=shape['JS_ASM_B_STACK_SIZE'] if shape is not None else p.cast('zext',p.load(b,C['JS_ASM_B_STACK_SIZE'],I16),I64);refs=p.address(stack,index=capacity,scale=16)
    count=shape['JS_ASM_B_REF_COUNT'] if shape is not None else p.cast('zext',p.load(b,C['JS_ASM_B_REF_COUNT'],I16),I64);end=p.address(refs,index=count,scale=8);fill(p,refs,end,8,c(0));p.store(sf,L['frame_refs'],refs)
    p.store(p.reg('runtime'),C['JS_ASM_RT_CURRENT_FRAME'],sf)
    p.end('native_frame_commit',p.load(b,C['JS_ASM_B_CPOOL'],P),p.load(b,C['JS_ASM_B_CODE'],P),stack,arguments,locals_,p.load(b,C['JS_ASM_B_REALM'],P))

def size_and_allocate(p,C,kind,args,b,inline=False):
    count=p.cast('zext',p.load(b,C['JS_ASM_B_ARG_COUNT'],I16),I32)
    copy=p.choose(p.compare('ult',args[5],count),count,c(0,I32));size=p.cast('zext',copy,I64)
    # Compiled bytecode dimensions are immutable inside this no-C region.
    # Keep their snapshots across frame/header/RC stores and the SP commit.
    shape={} if inline else None
    for field in ('JS_ASM_B_VAR_COUNT','JS_ASM_B_STACK_SIZE'):
        value=p.cast('zext',p.load(b,C[field],I16),I64)
        if inline:shape[field]=value
        size=p.binary('add',size,value)
    size=p.binary('mul',size,c(16));refs=p.cast('zext',p.load(b,C['JS_ASM_B_REF_COUNT'],I16),I64)
    if inline:shape['JS_ASM_B_REF_COUNT']=refs
    size=p.binary('add',size,p.binary('mul',refs,c(8)));size=p.binary('add',size,c(C['JS_ASM_CHILD_HEADER']+15));size=p.binary('and',size,c(-16))
    new=p.address(p.reg('native_sp'),index=p.binary('sub',c(0),size));limit=p.load(p.reg('runtime'),C['JS_ASM_RT_STACK_LIMIT'],P)
    ready,overflow=p.block('allocate_child'),p.block('stack_overflow');p.branch(p.compare('uge',new,limit),ready,overflow)
    p.at(overflow);publish(p,C);p.end('native_frame_overflow',args[0],kind=kind)
    p.at(ready);publish(p,C)
    if not inline:
        p.end('native_frame_allocate',*args,new,copy,kind=kind);return
    # Copying/padding arguments is larger and uncommon on matched calls. Keep
    # that owner-producing loop shared; only clone the borrowed-argv fast path.
    padded,borrowed=p.block('shared_argument_padding'),p.block('inline_borrowed_arguments')
    p.branch(p.compare('ne',copy,c(0,I32)),padded,borrowed)
    p.at(padded);p.end('native_frame_allocate',*args,new,copy,kind=kind)
    p.at(borrowed)
    parent=p.reg('state');child=p.emit('native_frame_inline_allocate',P,new)
    p.store(child,C['JS_ASM_CHILD_SAVED_SP'],parent);p.store(child,C['JS_ASM_CHILD_CONTINUE'],args[0])
    p.store(child,C['JS_ASM_CHILD_CALLER_CPOOL'],p.reg('constants'))
    initialize(p,C,kind,parent,*args[1:7],c(0,I32),child,b,shape=shape)

def verify_terminal(p,b,t,fail):
    expected={'native_frame_slow':PARAMS,'native_frame_poll':PARAMS,
              'native_frame_poll_abort':(I32,I64,P),'native_frame_poll_resume':(*PARAMS,P),
              'native_frame_overflow':(I64,),'native_frame_allocate':(*PARAMS,P,I32),
              'native_frame_commit':(P,)*6}
    if t.op not in expected or tuple(v.type for v in t.args)!=expected[t.op]:fail(b,'invalid frame-entry terminal ABI')
    kind=t.attrs.get('kind');role=p.spec.service
    if t.op=='native_frame_commit':valid=role in ('frame_init_call','frame_init_ctor','frame_init_getter') or role.startswith('frame_inline_call')
    elif t.op in ('native_frame_poll_abort','native_frame_poll_resume'):valid=kind in ('call','ctor','getter') and role=='frame_poll_result_'+kind
    elif t.op in ('native_frame_allocate','native_frame_overflow'):valid=kind in ('call','ctor','getter') and (role in ('frame_enter_'+kind,'frame_checked_'+kind) or role.startswith('frame_inline_call'))
    elif t.op=='native_frame_slow':valid=role in ('frame_enter_call','frame_enter_ctor','frame_enter_getter') or role.startswith('frame_inline_call')
    else:valid=kind in ('call','ctor','getter') and (role=='frame_enter_'+kind or role.startswith('frame_inline_call'))
    if not valid:fail(b,'frame terminal differs from its declared phase')
    if t.op=='native_frame_slow' and not role.startswith('frame_inline_call'):
        definitions={i.result:i for block in p.blocks for i in block.instructions}
        for index,value in enumerate(t.args):
            origin=definitions.get(value)
            if not origin or origin.op!='native_parameter' or origin.attrs.get('index')!=index:fail(b,'slow frame return must restore its original ABI lanes')

def terminal(f,t):
    from native_backend import bindings,dispatch_instructions
    regs=bindings(f,t.args);kind=t.attrs.get('kind');op=t.op
    if op=='native_frame_slow':f.terminal(op,['ret x7'],regs)
    elif op in ('native_frame_poll','native_frame_overflow'):f.terminal(op,['b '+f.m.symbol('qjs_bc_native_'+op.removeprefix('native_')+'_'+kind)],regs)
    elif op=='native_frame_allocate':
        regs=regs[:9]+[('x10',regs[9][1])]
        f.terminal(op,['mov x11, sp','mov sp, x8','stp x11, x0, [sp, #256]',f'str x27, [sp, #{f.m.c["JS_ASM_CHILD_CALLER_CPOOL"]}]','mov x0, x11','mov x7, x10','b '+f.m.symbol(symbol('frame_init_'+kind))],regs)
    elif op=='native_frame_commit':
        f.terminal(op,['mov x27, x0','mov x20, x1','mov x21, x2','mov x26, x3','mov x25, x4','mov x28, x5',
                      *dispatch_instructions(f)],regs)
    elif op=='native_frame_poll_resume':
        f.terminal(op,['add sp, sp, #64','mov x21, x8','b '+f.m.symbol(symbol('frame_checked_'+kind))],regs)
    elif op=='native_frame_poll_abort':
        code=['add sp, sp, #64','mov x21, x2']
        if kind!='call':code+=['mov x17, x1','mov x0, #0','mov x1, #6','ret x17']
        else:code+=['b '+f.m.symbol('qjs_bc_native_action')]
        f.terminal(op,code,regs)

def bridges(export,sym):
    out=[]
    for kind in ('call','ctor','getter'):
        out.append(export('qjs_bc_native_frame_poll_'+kind))
        out.append('    sub sp, sp, #64\n    stp x0, x1, [sp]\n    stp x2, x3, [sp, #16]\n    stp x4, x5, [sp, #32]\n    stp x6, x7, [sp, #48]\n'+state_argument(64)+'    CALL_C '+('js_asm_constructor_poll' if kind!='call' else 'js_asm_poll')+'\n    mov x2, sp\n    b '+sym(symbol('frame_poll_result_'+kind))+'\n')
        out.append(export('qjs_bc_native_frame_overflow_'+kind))
        out.append('    stp x0, x30, [sp, #-16]!\n'+state_argument(16)+'    CALL_C '+('js_asm_constructor_overflow' if kind!='call' else 'js_asm_call_stack_overflow')+'\n    ldp x16, x30, [sp], #16\n')
        if kind!='call':out.append('    ret x16\n')
        else:out.append('    ldr x21, [sp, #JS_ASM_SP]\n    b '+sym('qjs_bc_native_action')+'\n')
    return ''.join(out)

def audit_boundary(function,exit):
    """SP/register/RET authority belongs to specific phases, never arbitrary IR."""
    op=exit['kind'];role=function.get('native_role','');kind=role.rsplit('_',1)[-1] if role.endswith(('_ctor','_getter')) else 'call'
    expected=None
    if op=='native_frame_slow':
        if role not in ('frame_enter_call','frame_enter_ctor','frame_enter_getter') and not function.get('inline_frame'):raise ValueError('invalid frame slow return role')
        expected=['ret x7']
    elif op=='native_frame_inline_allocate':
        if not function.get('inline_frame') or role not in tuple('frame_inline_call'+str(n) for n in range(4)):
            raise ValueError('invalid inline allocation role')
        expected=['mov sp, x8']
    elif op=='native_inline_link':
        if not function.get('inline_frame'):raise ValueError('invalid inline link role')
        prefix='_' if exit['instructions'][1].split()[1].startswith('_') else ''
        expected=['bl .+8','b '+prefix+symbol('invoke_result_'+function['opcode']),'mov x0, x30']
    elif op=='native_frame_allocate':
        if role not in ('frame_enter_'+kind,'frame_checked_'+kind) and not function.get('inline_frame'):raise ValueError('invalid frame allocation role')
        expected=['mov x11, sp','mov sp, x8','stp x11, x0, [sp, #256]','str x27, [sp, #248]','mov x0, x11','mov x7, x10','b '+('_' if exit['instructions'][-1].split()[1].startswith('_') else '')+symbol('frame_init_'+kind)]
    elif op=='native_frame_poll_resume':
        if role!='frame_poll_result_'+kind:raise ValueError('invalid frame poll continuation')
        expected=['add sp, sp, #64','mov x21, x8','b '+('_' if exit['instructions'][-1].split()[1].startswith('_') else '')+symbol('frame_checked_'+kind)]
    elif op=='native_frame_poll_abort':
        if role!='frame_poll_result_'+kind:raise ValueError('invalid frame poll abort')
        expected=['add sp, sp, #64','mov x21, x2']
        if kind!='call':expected+=['mov x17, x1','mov x0, #0','mov x1, #6','ret x17']
        else:expected+=['b '+('_' if exit['instructions'][-1].split()[1].startswith('_') else '')+'qjs_bc_native_action']
    elif op=='native_frame_commit':
        if role not in ('frame_init_call','frame_init_ctor','frame_init_getter') and not role.startswith('frame_inline_call'):raise ValueError('invalid child commit role')
        expected=['mov x27, x0','mov x20, x1','mov x21, x2','mov x26, x3','mov x25, x4','mov x28, x5',
                  f'ldrb {function["dispatch_opcode"]}, [x20], #1',f'ldr x9, [x22, {function["dispatch_opcode"]}, uxtw #3]','br x9']
    if op=='native_frame_commit' and exit['instructions'][-1].startswith(('b qjs_bc_trace_','b _qjs_bc_trace_')):
        expected=expected[:-3]+['b '+('_' if exit['instructions'][-1].split()[1].startswith('_') else '')+'qjs_bc_trace_'+function['opcode']]
    if expected is not None and exit['instructions']!=expected:raise ValueError('invalid canonical frame boundary '+op)
    return sum(x.startswith(('ret ','br ')) for x in (expected or [])) if op!='native_frame_commit' else 0
