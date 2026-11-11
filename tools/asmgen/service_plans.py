"""Fixed-operand semantic calls with explicit owner and completion plans.

Slots count from the top. C takes only the owners named by `move`; all other
operands stay rooted until generated release continuations consume them.
"""
from dataclasses import dataclass
from operations import Operation
from ir import Builder,JSValue,I1,I32,I64,c,InputEffect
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

    @property
    def consumed(self):return tuple(a[1] for a in self.args if a[0]=='move')

    @property
    def service(self):
        kinds={'borrow':'borrowed_value','move':'input_value','copy':'owned_value','decode':I32}
        return Service(self.symbol,self.result,tuple(kinds[a[0]] for a in self.args))


PLANS={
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


def describe_plan(spec,from_service=False,release_stage=0):
    plan=PLANS[spec.name]
    g=Builder(spec,entry_abi='service_'+plan.result if from_service else 'stack')
    g.release_stage=release_stage
    if from_service:
        if not release_stage and not plan.error_after and plan.result!='void':
            error=g.block('service_error')
            if plan.result=='value':condition=g.emit('runtime_ok',I1)
            else:condition=g.compare('sge',g.emit('runtime_result',I32),c(0,I32))
            g.guard(condition,error)
        else:error=None
        result=runtime_value(g) if plan.result=='value' else g.emit('runtime_result',I32) if plan.result!='void' else c(0,I32)
        g.end('complete_service',result)
        if error:g.at(error).end('raise')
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
        args=[]
        for arg in plan.args:
            kind=arg[0]
            if kind=='decode':value=decoded
            else:
                operand=g.inputs[arg[1]]
                value=g.move_operand(operand) if kind=='move' else g.operand_value(operand)
                if kind=='copy':value=g.retain(value)
            args.append(value)
        g.end('service',*args)
    return g.build()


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
