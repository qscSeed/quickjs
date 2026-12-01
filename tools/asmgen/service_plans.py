"""Fixed-operand semantic calls with explicit owner and completion plans.

Slots count from the top. C takes only the owners named by `move`; all other
operands stay rooted until generated release continuations consume them.
"""
from dataclasses import dataclass
from operations import Operation
from ir import Builder,JSValue,I1,I32,I64,SLOT,FrameRoot,c,InputEffect
from runtime_ir import Service,runtime_value


@dataclass(frozen=True)
class Plan:
    symbol: str
    result: str
    pop: int
    push: int
    args: tuple
    release: tuple = ()
    keep: tuple = ()
    decoder: str | None = None
    error_after: bool = False
    fast_tags: frozenset = frozenset()
    call_tags: frozenset = frozenset()
    zero_error: str | None = None
    fast_store: str | None = None
    atom_slot: int | None = None
    object_guard: int | None = None
    guard_error: str = 'js_asm_rt_bad_in'
    alternate_symbol: str | None = None
    alternate_args: tuple = ()

    @property
    def consumed(self):return tuple(a[1] for a in self.args if a[0]=='move')

    @property
    def service(self):
        kinds={'borrow':'borrowed_value','move':'input_value','copy':'owned_value','decode':I32,'top':SLOT,'selected':'borrowed_value','atom':I32}
        return Service(self.symbol,self.result,tuple(kinds[a[0]] for a in self.args))


PLANS={
 'put_field':Plan('js_asm_ic_set','status',2,0,(('borrow',1),('decode',),('move',0),('borrow',1)),(1,),decoder='u32',error_after=True,fast_store='field'),
 'put_array_el':Plan('js_asm_rt_set_key','status',3,0,(('borrow',2),('move',1),('move',0)),(2,),error_after=True,fast_store='array'),
 'delete':Plan('js_asm_rt_delete','bool',2,1,(('borrow',1),('atom',)),(1,0),atom_slot=0),
 'in':Plan('js_asm_rt_has','bool',2,1,(('borrow',0),('atom',)),(1,0),atom_slot=1,object_guard=0),
 'private_in':Plan('js_asm_rt_own','bool',2,1,(('borrow',1),('atom',)),(1,0),atom_slot=0,object_guard=1,alternate_symbol='js_asm_rt_brand',alternate_args=(1,0)),
 'get_super_value':Plan('js_asm_rt_get','value',3,1,(('borrow',1),('atom',),('borrow',2)),(0,1,2),atom_slot=0),
 'put_super_value':Plan('js_asm_rt_set','status',4,0,(('borrow',2),('atom',),('move',0),('borrow',3)),(3,2,1),error_after=True,atom_slot=1,object_guard=2,guard_error='js_asm_rt_bad_object'),
 'using_check':Plan('js_asm_control_using_method','value',1,2,(('decode',),('borrow',0)),keep=(0,),decoder='u8'),
 'check_brand':Plan('js_asm_control_check_brand','status',2,2,(('borrow',1),('borrow',0)),keep=(1,0),zero_error='js_asm_control_brand_error'),
 'append':Plan('js_asm_rt_append','status',3,2,(('top',),),(0,),(2,1)),
 'copy_data_properties':Plan('js_asm_rt_copy','status',3,3,(('selected',0,3),('selected',2,7),('selected',5,7)),keep=(2,1,0),decoder='u8'),
 'to_object':Plan('js_asm_rt_object','value',1,1,(('borrow',0),),(0,),fast_tags=frozenset([-1])),
 'to_propkey':Plan('js_asm_rt_key','value',1,1,(('borrow',0),),(0,),fast_tags=frozenset([0,-7,-8])),
 'set_proto':Plan('js_asm_rt_prototype','status',2,1,(('borrow',1),('borrow',0)),(0,),(1,),call_tags=frozenset([-1,2])),
 'get_private_field':Plan('js_asm_rt_get_private','value',2,1,(('borrow',1),('borrow',0)),(0,1),error_after=True),
 'put_private_field':Plan('js_asm_rt_set_private','status',3,0,(('borrow',2),('borrow',0),('move',1)),(2,0),error_after=True),
 'define_private_field':Plan('js_asm_rt_define_private','status',3,1,(('borrow',2),('borrow',1),('move',0)),(1,),(2,),error_after=True),
 'define_field':Plan('js_asm_rt_define','status',2,1,(('borrow',1),('decode',),('move',0)),keep=(1,),decoder='u32',error_after=True),
 'set_name':Plan('js_asm_rt_name','status',1,1,(('borrow',0),('decode',)),keep=(0,),decoder='u32'),
 'set_name_computed':Plan('js_asm_rt_name_key','status',2,2,(('borrow',0),('borrow',1)),keep=(1,0)),
 'set_home_object':Plan('js_asm_rt_home','void',2,2,(('borrow',0),('borrow',1)),keep=(1,0)),
 'define_array_el':Plan('js_asm_rt_define_key','status',3,2,(('borrow',2),('copy',1),('move',0)),keep=(2,1),error_after=True),
 'regexp':Plan('js_asm_control_regexp','value',2,1,(('move',1),('move',0)),error_after=True),
 'get_super':Plan('js_asm_control_super','value',1,1,(('borrow',0),),(0,)),
 'import':Plan('js_asm_control_import','value',2,1,(('borrow',1),('borrow',0)),(1,0)),
 'add_brand':Plan('js_asm_control_add_brand','status',2,0,(('borrow',1),('borrow',0)),(1,0)),
 'instanceof':Plan('js_asm_rt_instance','bool',2,1,(('borrow',1),('borrow',0)),(1,0)),
}


def plan_operations():
    return [Operation(n,'service_plan',p.pop,push_count=p.push,decoder=p.decoder,service=n) for n,p in PLANS.items()]


def effects(spec):
    plan=PLANS[spec.name]
    return tuple(InputEffect.TRANSFER if i in plan.consumed else InputEffect.RELEASE if i in plan.release else InputEffect.KEEP for i in range(plan.pop))


def describe_plan(spec,from_service=False,release_stage=0,constants=None):
    plan=PLANS[spec.name]
    if not from_service and plan.fast_store:
        from heap_ir import describe_heap
        return describe_heap(spec,constants)
    if not from_service and plan.atom_slot is not None:
        from atom_ir import describe_atom
        return describe_atom(spec)
    g=Builder(spec,entry_abi='service_'+plan.result if from_service else 'stack')
    g.release_stage=release_stage
    if from_service:
        if not release_stage and not plan.error_after and plan.result!='void':
            error=g.block('service_error')
            if plan.result=='value':condition=g.emit('runtime_ok',I1)
            else:condition=g.compare('sge',g.emit('runtime_result',I32),c(0,I32))
            g.guard(condition,error)
        else:error=None
        zero_error=None
        if not release_stage and plan.zero_error:
            zero_error=g.block('invalid_brand')
            g.guard(g.compare('ne',g.emit('runtime_result',I32),c(0,I32)),zero_error)
        result=runtime_value(g) if plan.result=='value' else g.emit('runtime_result',I32) if plan.result!='void' else c(0,I32)
        g.end('complete_service',result)
        if error:g.at(error).end('raise')
        if zero_error:g.at(zero_error).end('plan_error')
    else:
        if plan.fast_tags:
            identity,convert=g.block('already_converted'),g.block('convert_value')
            g.branch(g.tag_in(g.inputs[0],plan.fast_tags),identity,convert)
            g.at(identity).end('identity')
            g.at(convert)
        if plan.call_tags:
            invoke,skip=g.block('applicable_value'),g.block('ignore_value')
            g.branch(g.tag_in(g.inputs[0],plan.call_tags),invoke,skip)
            g.at(skip).end('skip_service',c(0,I32))
            g.at(invoke)
        decoded=g.decode(spec.decoder) if spec.decoder else None
        args=arguments(g,plan,decoded)
        g.end('service',*args)
    return g.build()


def arguments(g,plan,decoded,atom=None):
    args=[]
    for arg in plan.args:
        kind=arg[0]
        if kind=='decode':value=decoded
        elif kind=='atom':value=atom
        elif kind=='top':value=g.emit('vm_top',SLOT)
        elif kind=='selected':
            selected=g.binary('and',g.binary('lshr',decoded,c(arg[1],I32)),c(arg[2],I32))
            offset=g.binary('sub',c(0),g.binary('add',g.cast('zext',selected,I64),c(1)))
            pointer=g.address(g.emit('vm_top',SLOT),offset,16,kind=SLOT)
            root=FrameRoot('operand_selection');g.borrow_roots.add(root.owner)
            value=g.load_value(pointer,root)
        else:
            operand=g.inputs[arg[1]]
            value=g.move_operand(operand) if kind=='move' else g.operand_value(operand)
            if kind=='copy':value=g.retain(value)
        args.append(value)
    return args


def verify_plan(spec):
    plan=PLANS[spec.name]
    consumed=set(plan.consumed)
    released=set(plan.release)
    kept=set(plan.keep)
    if len(consumed)!=len(plan.consumed) or len(released)!=len(plan.release) or len(kept)!=len(plan.keep):raise ValueError('duplicate owner in service plan')
    if consumed & released or consumed & kept or released & kept or consumed|released|kept!=set(range(plan.pop)):
        raise ValueError('service plan must partition every input owner exactly once')
    result_count=int(plan.result in ('value','bool'))
    if len(plan.keep)+result_count!=plan.push:raise ValueError('service output count differs from owner plan')
    if consumed and not plan.error_after:raise ValueError('consuming C service must remove transferred cells before unwinding')
    # Surviving cells retain their order and physical position. More involved
    # shuffles use the separate, verified stack-transform IR.
    if tuple(sorted(plan.keep,reverse=True))!=plan.keep:raise ValueError('service cannot reorder surviving inputs')
    if plan.keep and plan.keep!=tuple(range(plan.pop-1,plan.pop-len(plan.keep)-1,-1)):raise ValueError('service must preserve its bottom prefix')
    return plan
