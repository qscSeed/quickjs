"""Typed continuations for frame/bridge algorithms, independent of registers.

The native boundary has eight scalar ABI lanes. Memory ranges and ownership
roles are explicit: borrowed call fields, retained copied arguments, moved
results and left-to-right consumed ranges. Fixed registers/native SP are read
through declared ABI operations and written only by canonical terminal commits.
"""
from ir import Builder,Pointer,I1,I8,I16,I32,I64,c
from operations import Operation
P=Pointer('native')

SERVICES={
 'destroy':('js_asm_destroy_value',(I64,I64),False),
 'get':('js_asm_rt_get',(I64,I64,I32,I64,I64),False),
 'get_key':('js_asm_rt_get_key',(I64,I64,I64,I64),False),
 'close_refs':('js_asm_call_close_refs',(),False),
 'prepare_ctor':('js_asm_prepare_base_constructor',(I64,I64,I64,I64),False),
 'ctor_generic':('js_asm_control_call_constructor',(I64,I64,I64,I64,I32,P),False),
}
PROPERTY=('get_field','get_field2','get_length','get_array_el','get_array_el2','get_array_el3')
CALLS=('call','tail_call','call_method','tail_call_method','call0','call1','call2','call3','call_constructor')
ROLES={}

def define(role,opcode,parameters=(),ownership='boundary'):
    record=(opcode,tuple(parameters),ownership)
    if role in ROLES and ROLES[role]!=record:raise ValueError('conflicting native ABI '+role)
    ROLES[role]=record

def symbol(role):return 'qjs_bc_resume_native_'+role

class N(Builder):
    def __init__(self,role,C):
        opcode,params,ownership=ROLES[role]
        super().__init__(Operation(opcode,'native',0,push_count=0,service=role),entry_abi='native')
        self.phase='native_'+role;self.C=C
    def param(self,index,t=None):
        t=t or ROLES[self.spec.service][1][index]
        return self.emit('native_parameter',t,index=index)
    def reg(self,bank):return self.emit('native_register',P,bank=bank)
    def address(self,base,offset=0,index=None,scale=1):
        return super().address(base,index if index is not None else c(0),scale,offset,P)
    def load(self,base,offset=0,t=I64):return super().load(self.address(base,offset),t)
    def store(self,base,offset,value):self.emit('native_store',I1,self.address(base,offset),value)
    def value(self,base,offset=0):return (self.load(base,offset),self.load(base,offset+8))
    def put(self,base,offset,pair):
        self.store(base,offset,pair[0]);self.store(base,offset+8,pair[1])
    def dec(self,pair,*,live_callee=False):return self.emit('native_decref',I1,*pair,live_callee=live_callee)
    def retain(self,pair):self.emit('native_retain',I1,*pair)
    def service(self,key,args,resume):self.end('native_service',*args,key=key,resume=resume)
    def jump_native(self,role,*args):self.end('native_jump',*args,target=role)
    def dispatch(self,sp,pair=None):self.end('native_dispatch',sp,*(pair or ()),cached=pair is not None)
    def raise_(self):self.end('native_raise')
    def scratch(self):return self.reg('state')

def valid(p):return p.spec.family=='native' and p.entry_abi=='native' and p.spec.service in ROLES and p.phase=='native_'+p.spec.service and not p.inputs and p.spec.pop==p.spec.push==0

def verify_instruction(p,b,i,fail,definitions=None,dom=None):
    if not valid(p):fail(b,'undeclared native continuation ABI')
    op,a,t=i.op,i.args,i.result.type
    if op=='native_ic_holder':
        from feedback_ir import verify_weak_holder
        verify_weak_holder(p,b,i,fail,definitions,dom)
    elif op=='native_parameter':
        n=i.attrs.get('index');params=ROLES[p.spec.service][1]
        if a or not isinstance(n,int) or not 0<=n<len(params) or t!=params[n]:fail(b,'native parameter differs from its ABI lane')
    elif op=='native_register':
        if a or t!=P or i.attrs.get('bank') not in ('state','pc','sp','runtime','context','locals','args','native_sp','constants'):fail(b,'undeclared native register read')
    elif op=='native_code_address':
        if a or t!=I64 or not p.spec.service.startswith('frame_inline_call') or i.attrs.get('target')!='slow':fail(b,'invalid inline call continuation')
    elif op=='native_frame_inline_allocate':
        if len(a)!=1 or a[0].type!=P or t!=P or not p.spec.service.startswith('frame_inline_call'):fail(b,'invalid inline child allocation')
    elif op=='native_inline_link':
        if a or t!=I64 or not p.spec.service.startswith('frame_inline_call'):fail(b,'invalid local return link')
    elif op=='native_interrupt_tick':
        origin=next((i for block in p.blocks for i in block.instructions if a and i.result==a[0]),None)
        if len(a)!=1 or a[0].type!=P or t!=I1 or not p.spec.service.startswith('flow_destroyed_') or not origin or origin.op!='native_register' or origin.attrs.get('bank')!='context':fail(b,'interrupt tick requires its declared caller context')
    elif op=='native_store':
        if len(a)!=2 or a[0].type!=P or a[1].type not in (P,I64,I32,I16,I8) or t!=I1:fail(b,'native store requires a typed address/value')
    elif op in ('native_decref','native_retain'):
        if len(a)!=2 or any(v.type!=I64 for v in a) or t!=I1:fail(b,'native owner operation requires value lanes')
        if i.attrs.get('live_callee') and (op!='native_decref' or p.spec.service not in tuple('invoke_result_call'+str(n) for n in range(4)) or a[1]!=c(-1)):
            fail(b,'positive reference count requires a live compact callee')
        if op=='native_retain' and not p.spec.service.startswith(('frame_init_','frame_args_','frame_inline_call','builtin_','property_accessor_','property_ic_','property_start_')):fail(b,'undeclared native owner acquisition')
    else:fail(b,'unknown native instruction')

def verify_terminal(p,b,t,fail):
    if not valid(p):fail(b,'undeclared native boundary')
    if t.op=='native_service':
        key=t.attrs.get('key');resume=t.attrs.get('resume')
        if key not in SERVICES or tuple(v.type for v in t.args)!=SERVICES[key][1] or resume not in ROLES:fail(b,'invalid native C service signature/continuation')
        returns=() if key in ('destroy','close_refs') else (I64,I64)
        if ROLES[resume][1]!=returns:fail(b,'native C result differs from continuation ABI')
    elif t.op=='native_jump':
        target=t.attrs.get('target')
        if target and target.startswith('property_ic_'):fail(b,'IC entry requires a guarded stack-handler handoff')
        if target not in ROLES or tuple(v.type for v in t.args)!=ROLES[target][1]:fail(b,'native jump ABI mismatch')
    elif t.op=='native_dispatch':
        if len(t.args)!=(3 if t.attrs['cached'] else 1) or t.args[0].type!=P or any(v.type!=I64 for v in t.args[1:]):fail(b,'native dispatch requires its final stack and optional owner')
    elif t.op=='native_raise':
        if t.args:fail(b,'native exception boundary has no argument')
    elif t.op in ('native_raise_sp','native_property_commit'):
        if len(t.args)!=(1 if t.op=='native_raise_sp' else 3) or t.args[0].type!=P or any(v.type!=I64 for v in t.args[1:]):fail(b,'invalid native stack/result commit')
    elif t.op=='native_call_done':
        if t.args or not p.spec.service.startswith('invoke_result_tail'):fail(b,'frame completion requires its tail-call role')
    elif t.op in ('native_builtin_fallback', 'native_builtin_result', 'native_builtin_push_grow'):
        from builtin_ir import BUILTINS
        success = t.op == 'native_builtin_result'
        params = {i.result: i for block in p.blocks for i in block.instructions}
        link = params.get(t.args[0] if success else t.args[-1]) if t.args else None
        roles = {'builtin_'+name.lower() for name, _, _ in BUILTINS}
        roles.add('builtin_push_variadic')
        roles.add('builtin_char_code_at_general')
        resumed_push = success and p.spec.service == 'builtin_push_after_grow'
        if resumed_push:
            roles.add('builtin_push_after_grow')
        if (p.spec.service not in roles
                or tuple(v.type for v in t.args) != ((I64,I64,I64) if success else (I64,I64,I64,I32,P,I64))
                or not link or link.op != 'native_parameter' or link.attrs['index'] != (4 if resumed_push else 7)):
            fail(b,'builtin exit requires its caller-supplied continuation')
        if not success:
            if t.op == 'native_builtin_push_grow' and p.spec.service not in ('builtin_push', 'builtin_push_variadic'):
                fail(b, 'checked array growth requires the push builtin')
            for value, index in zip(t.args, (1, 3, 4, 5, 6, 7)):
                origin = params.get(value)
                if not origin or origin.op != 'native_parameter' or origin.attrs['index'] != index:
                    fail(b, 'builtin slow exit must preserve its original call operands')
    elif t.op in ('native_ic_fallback','native_ic_miss'):
        definitions={i.result:i for block in p.blocks for i in block.instructions}
        atom=definitions.get(t.args[0]) if len(t.args)==1 else None
        if (p.spec.service!='property_ic_'+p.spec.name or tuple(v.type for v in t.args)!=(I32,) or
            not atom or atom.op!='native_parameter' or atom.attrs['index']!=1):
            fail(b,'IC cold exit must preserve its original atom')
    elif t.op=='native_getter_invoke':
        if p.spec.service!='property_getter_'+p.spec.name or tuple(v.type for v in t.args)!=(I64,I64,I64,I64,I32,P) or t.args[4]!=c(0,I32) or not isinstance(t.attrs.get('fast'),bool):
            fail(b,'getter invocation requires its retained zero-argument accessor')
        definitions={i.result:i for block in p.blocks for i in block.instructions}
        for index,value in enumerate(t.args[:2]):
            origin=definitions.get(value)
            if not origin or origin.op!='native_parameter' or origin.attrs.get('index')!=index:
                fail(b,'getter invocation must preserve its retained callee')
        argv=definitions.get(t.args[5])
        if not argv or argv.op!='native_register' or argv.attrs.get('bank')!='sp':
            fail(b,'zero-argument getter must borrow the current operand boundary')
    elif t.op=='native_inline_slow':
        from builtin_ir import supports
        lanes = (I64,I64,I64,I64,I32,P)
        valid_lanes = (lanes, lanes+(I64,)) if supports(p.spec.name) else (lanes,)
        if not p.spec.service.startswith('frame_inline_call') or tuple(v.type for v in t.args) not in valid_lanes:fail(b,'invalid inline invocation fallback')
    else:
        from native_frame import verify_terminal as frame_terminal
        frame_terminal(p,b,t,fail)


def range_release(p,start,end,done,callback,tag_first=False,protected=()):
    """Consume [start,end) left-to-right, carrying cursor across destruction."""
    state=p.reg('state');entry=p.current;loop=p.block('owned_range');inspect=p.block('release_slot');p.jump(loop);p.at(loop)
    cursor=p.merge(P,[(start,entry)]);p.branch(p.compare('ult',cursor,end),inspect,done);p.at(inspect)
    next_=p.address(cursor,16)
    if tag_first:
        tag=p.load(cursor,8);ref,skip=p.block('reference_slot'),p.block('immediate_slot')
        p.branch(p.compare('slt',tag,c(0)),ref,skip)
        p.at(skip);p.jump(loop);p.add_incoming(cursor,next_,skip);p.at(ref)
        value=(p.load(cursor),tag)
    else:value=p.value(cursor)
    dead=p.dec(value)
    destroy,advance=p.block('destroy_slot'),p.block('advance_slot');p.branch(dead,destroy,advance)
    p.at(destroy)
    for offset,pair in protected:p.put(state,offset,pair)
    p.store(state,p.C['JS_ASM_SCRATCH'],next_);p.service('destroy',value,callback)
    p.at(advance);p.jump(loop);p.add_incoming(cursor,next_,advance)


def property_programs(op,C,length_atom):
    for phase,params in [('start',()),('result',(I64,I64)),('commit',())]:define('property_'+phase+'_'+op.name,op.name,params,'property result transferred once; receiver released after success')
    result=[];role=lambda phase:'property_'+phase+'_'+op.name
    p=N(role('start'),C);sp=p.reg('sp')
    if op.family=='field':
        recv=p.value(sp,-16);atom=c(length_atom,I32) if op.length else p.load(p.reg('pc'),-8,I32)
        p.service('get',(*recv,atom,*recv),role('result'))
    else:
        key=p.value(sp,-16)
        if op.name=='get_array_el3':p.retain(key)
        p.service('get_key',(*p.value(sp,-32),*key),role('result'))
    result.append(p.build())
    p=N(role('result'),C);pair=(p.param(0),p.param(1));sp=p.reg('sp');state=p.reg('state')
    good,bad=p.block('property_value'),p.block('property_exception');p.branch(p.compare('ne',pair[1],c(6)),good,bad)
    p.at(bad)
    if op.family=='indexed' and op.name!='get_array_el3':
        if op.keep:p.put(sp,-16,(c(0),c(3)))
        else:p.end('native_raise_sp',p.address(sp,-16))
    if not p.current.terminator:p.raise_()
    p.at(good)
    if not op.keep:
        receiver=p.value(sp,-16 if op.family=='field' else -32);dead=p.dec(receiver)
        release,finish=p.block('release_receiver'),p.block('finish_property');p.branch(dead,release,finish)
        p.at(release);p.put(state,C['JS_ASM_SCRATCH']+16,pair);p.service('destroy',receiver,role('commit'));p.at(finish)
    property_commit(p,C,op,pair);result.append(p.build())
    p=N(role('commit'),C);state=p.reg('state');pair=p.value(state,C['JS_ASM_SCRATCH']+16)
    property_commit(p,C,op,pair);result.append(p.build())
    if not op.keep:
        define(role('destroy'),op.name,(I64,I64,I64,I64,I64,I64),'retained result survives destruction of the already-consumed receiver')
        p=N(role('destroy'),C);state=p.reg('state');p.put(state,C['JS_ASM_SCRATCH']+16,(p.param(0),p.param(1)));p.service('destroy',(p.param(4),p.param(5)),role('commit'));result.append(p.build())
    return result


def property_commit(p,C,op,pair):
    delta=16*(op.physical_push-op.pop)
    p.end('native_property_commit',p.address(p.reg('sp'),delta),*pair)


def invoke_programs(op,C):
    for phase,params in [('result',(I64,I64)),('cleanup',())]:define('invoke_'+phase+'_'+op.name,op.name,params,'result protected; caller operand range consumed before publication')
    result=[];role=lambda phase:'invoke_'+phase+'_'+op.name
    p=N(role('result'),C);value=(p.param(0),p.param(1));ok,bad=p.block('call_return'),p.block('call_exception');p.branch(p.compare('ne',value[1],c(6)),ok,bad)
    p.at(bad);p.raise_();p.at(ok);state=p.reg('state')
    if op.name.startswith('tail'):
        p.put(state,C['JS_ASM_RESULT'],value);p.end('native_call_done');return [p.build()]
    slots=2 if 'method' in op.name or op.name=='call_constructor' else 1
    argv=p.load(state,C['JS_ASM_SCRATCH']+8,P);cursor=p.address(argv,-slots*16)
    invoke_cleanup(p,C,op,cursor,unroll=op.name[-1:].isdigit(),result=value,argv=argv);result.append(p.build())
    p=N(role('cleanup'),C);state=p.reg('state');cursor=p.load(state,C['JS_ASM_SCRATCH'],P)
    invoke_cleanup(p,C,op,cursor);result.append(p.build());return result


def invoke_cleanup(p,C,op,cursor,unroll=False,result=None,argv=None):
    state=p.reg('state');end=p.reg('sp');done=p.block('arguments_released')
    result=result or p.value(state,C['JS_ASM_SCRATCH']+16)
    argv=argv or p.load(state,C['JS_ASM_SCRATCH']+8,P)
    if unroll:
        # Compact call opcodes declare their arity. Remove the generic range
        # loop, retaining its continuation only after an actual C destructor.
        for index in range(op.literal+1):
            slot=p.address(cursor,index*16)
            # This path follows a successful invocation, so its function slot
            # is an object even for a C callable/proxy. Argument slots and the
            # post-destructor range continuation retain generic tag handling.
            value=(p.load(slot),c(-1)) if index==0 else p.value(slot)
            dead=p.dec(value,live_callee=index==0)
            destroy,advance=p.block('destroy_argument_'+str(index)),p.block('argument_'+str(index)+'_released')
            p.branch(dead,destroy,advance);p.at(destroy)
            p.put(state,C['JS_ASM_SCRATCH']+16,result);p.store(state,C['JS_ASM_SCRATCH'],p.address(slot,16));p.service('destroy',value,'invoke_cleanup_'+op.name);p.at(advance)
        p.jump(done)
    else:range_release(p,cursor,end,done,'invoke_cleanup_'+op.name,protected=[(C['JS_ASM_SCRATCH']+16,result)])
    p.at(done)
    slots=2 if 'method' in op.name or op.name=='call_constructor' else 1
    final=p.address(argv,(1-slots)*16)
    p.put(final,-16,result);p.dispatch(final)


def programs(ops,C,length_atom,cached=False):
    result=[]
    from native_control import arithmetic
    for op in ops:
        if op.family in ('numeric','post') and not op.name.startswith('strict'):result.append(arithmetic(op,C))
        if op.family=='flow':
            from native_control import flow_programs
            result+=flow_programs(op,C,cached)
        if op.family in ('field','indexed') and op.name in PROPERTY:result+=property_programs(op,C,length_atom)
        if op.family=='indexed' or op.name=='put_array_el':
            from keyed_ir import programs as keyed_programs
            result+=keyed_programs(op,C)
        if op.family in ('field','indexed'):
            from field_getters import programs as getter_programs
            result+=getter_programs(op,C)
            from feedback_ir import programs as ic_programs
            result+=ic_programs(op,C)
        if op.family=='invocation' and op.name!='call_constructor':
            result+=invoke_programs(op,C)
    from builtin_ir import programs as builtin_programs, supports
    if any(op.family == 'invocation' and supports(op.name) for op in ops):
        result += builtin_programs(C)
    from native_frame import constructor,cleanup
    ctor=next((o for o in ops if o.name=='call_constructor'),None)
    if ctor:result+=constructor(C,ctor)
    if any(o.family=='invocation' for o in ops):
        from native_entry import programs as entries
        from native_control import root_programs
        result+=cleanup(C)+entries(C)+root_programs(C)
    if any(o.family=='field' for o in ops):
        from native_entry import programs as entries
        result+=entries(C,kinds=('getter',))
    return result
