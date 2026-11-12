"""Call-frame and constructor algorithms; terminal templates only commit ABI."""
from ir import I1,I8,I16,I32,I64,c
from native_ir import N,P,define,symbol,range_release,invoke_programs

# JSStackFrame and JSAsmState fields not used by ordinary opcode descriptions.
import json
from pathlib import Path
LAYOUT=json.loads(Path(__file__).with_name('contract.json').read_text())['native_layout']

def constructor(C,op):
    roles={'prepared':(I64,I64),'returned':(I64,I64),'keep_return':(),
           'keep_receiver':(),'abandon':(),'generic':()}
    for phase,args in roles.items():define('ctor_'+phase,op.name,args,'prepared receiver and return value each consumed exactly once')
    role=lambda phase:'ctor_'+phase
    result=invoke_programs(op,C)
    p=N(role('prepared'),C);value=(p.param(0),p.param(1));good,bad=p.block('prepared'),p.block('exception')
    p.branch(p.compare('eq',value[1],c(6)),bad,good);p.at(bad);p.raise_();p.at(good)
    ready,generic=p.block('native_receiver'),p.block('generic_constructor');p.branch(p.compare('eq',value[1],c(4)),generic,ready)
    p.at(generic);p.jump_native(role('generic'));p.at(ready);state=p.reg('state');p.put(state,C['JS_ASM_SCRATCH']+16,value)
    argc=p.load(state,C['JS_ASM_SCRATCH'],I32);argv=p.load(state,C['JS_ASM_SCRATCH']+8,P)
    function=p.value(argv,-32);target=p.load(argv,-16)
    p.end('native_ctor_enter',*function,*value,argc,argv,target);result.append(p.build())
    p=N(role('returned'),C);value=(p.param(0),p.param(1));state=p.reg('state')
    # State.RESULT protects the returned owner while SCRATCH still owns receiver.
    p.put(state,C['JS_ASM_RESULT'],value)
    keep,receiver=p.block('keep_return'),p.block('keep_receiver')
    is_object=p.compare('eq',value[1],c(-1));is_exception=p.compare('eq',value[1],c(6))
    p.branch(p.binary('or',is_object,is_exception),keep,receiver)
    for block,pair,phase in [(keep,None,'keep_return'),(receiver,value,'keep_receiver')]:
        p.at(block);pair=pair or p.value(state,C['JS_ASM_SCRATCH']+16);dead=p.dec(pair)
        destroy,done=p.block('destroy_'+phase),p.block('finish_'+phase);p.branch(dead,destroy,done)
        p.at(destroy);p.service('destroy',pair,role(phase));p.at(done);p.jump_native(role(phase))
    result.append(p.build())
    for phase,offset in [('keep_return',C['JS_ASM_RESULT']),('keep_receiver',C['JS_ASM_SCRATCH']+16)]:
        p=N(role(phase),C);p.jump_native('invoke_result_call_constructor',*p.value(p.reg('state'),offset));result.append(p.build())
    p=N(role('abandon'),C);value=p.value(p.reg('state'),C['JS_ASM_SCRATCH']+16);dead=p.dec(value)
    destroy,done=p.block('release_receiver'),p.block('generic');p.branch(dead,destroy,done)
    p.at(destroy);p.service('destroy',value,role('generic'));p.at(done);p.jump_native(role('generic'));result.append(p.build())
    p=N(role('generic'),C);state=p.reg('state');argc=p.load(state,C['JS_ASM_SCRATCH'],I32);argv=p.load(state,C['JS_ASM_SCRATCH']+8,P)
    p.service('ctor_generic',(*p.value(argv,-32),*p.value(argv,-16),argc,argv),'invoke_result_call_constructor');result.append(p.build())
    return result

def cleanup(C):
    for phase in ('start','init','range'):define('frame_return_'+phase,'return',(),'close captures before consuming copied arguments and locals left-to-right')
    result=[];p=N('frame_return_start',C);start_frame_cleanup(p,C);result.append(p.build())
    for phase in ('init','range'):
        p=N('frame_return_'+phase,C);state=p.reg('state')
        cursor=p.address(state,C['JS_ASM_CHILD_HEADER']) if phase=='init' else p.load(state,C['JS_ASM_SCRATCH'],P)
        finish_frame(p,C,cursor);result.append(p.build())
    return result


def start_frame_cleanup(p,C,parent=None):
    state=p.reg('state');b=p.load(state,C['JS_ASM_STATE_B'],P)
    has=p.compare('ne',p.load(b,C['JS_ASM_B_REF_COUNT'],I16),c(0,I16));close,done=p.block('close_captures'),p.block('release_values');p.branch(has,close,done)
    p.at(close);p.service('close_refs',(),'frame_return_init');p.at(done)
    finish_frame(p,C,p.address(state,C['JS_ASM_CHILD_HEADER']),parent=parent)


def finish_frame(p,C,cursor,parent=None):
    state=p.reg('state');done=p.block('restore_parent')
    range_release(p,cursor,p.reg('sp'),done,'frame_return_range',tag_first=True);p.at(done)
    sf=p.address(state,C['JS_ASM_CHILD_SF']);prev=p.load(sf,LAYOUT['frame_previous'],P)
    p.store(p.reg('runtime'),C['JS_ASM_RT_CURRENT_FRAME'],prev)
    # The root/child guard already read this immutable frame link. Reuse that
    # snapshot on the no-C path; destructor/close-ref resumes read it afresh.
    if parent is None:parent=p.load(state,C['JS_ASM_PARENT'],P)
    b=p.load(parent,C['JS_ASM_STATE_B'],P)
    p.end('native_frame_return',*p.value(state,C['JS_ASM_RESULT']),p.load(state,LAYOUT['caller_context'],P),parent,
          p.load(prev,LAYOUT['frame_args'],P),p.load(prev,LAYOUT['frame_locals'],P),
          p.load(parent,C['JS_ASM_PC'],P),p.load(parent,C['JS_ASM_SP'],P),p.load(b,C['JS_ASM_B_CPOOL'],P),
          p.load(state,C['JS_ASM_CHILD_SAVED_SP'],P),p.load(state,C['JS_ASM_CHILD_CONTINUE']))

def verify_terminal(p,b,t,fail):
    expected={'native_ctor_enter':(I64,I64,I64,I64,I32,P,I64),
              'native_frame_return':(I64,I64,P,P,P,P,P,P,P,P,I64)}
    if t.op not in expected:
        if t.op.startswith('native_frame_'):
            from native_entry import verify_terminal
        else:
            from native_control import verify_terminal
        return verify_terminal(p,b,t,fail)
    if tuple(v.type for v in t.args)!=expected[t.op]:fail(b,'invalid native frame terminal ABI')
    if t.op=='native_ctor_enter' and p.spec.service!='ctor_prepared':fail(b,'constructor entry needs its prepared-receiver role')
    if t.op=='native_frame_return' and p.spec.service not in ('frame_return_start','frame_return_init','frame_return_range','root_exit'):fail(b,'frame restore requires completed cleanup')

def terminal(f,t):
    from native_backend import bindings
    if t.op=='native_ctor_enter':
        args=[('x'+str(n+1),value) for n,(_,value) in enumerate(bindings(f,t.args))]
        f.terminal('native_constructor_entry',['b '+f.m.symbol('qjs_bc_native_ctor_call')],args)
    elif t.op=='native_frame_return':
        f.terminal('native_frame_return',['mov x28, x2','mov x19, x3','mov x26, x4','mov x25, x5',
                   'mov x20, x6','mov x21, x7','mov x27, x8','mov sp, x9','ret x10'],bindings(f,t.args))
    else:
        if t.op.startswith('native_frame_'):
            from native_entry import terminal
        else:
            from native_control import terminal
        terminal(f,t)
