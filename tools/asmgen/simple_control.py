"""Small numeric, constructor-guard and owned-exception descriptions."""
from operations import Operation
from ir import Builder,I1,I32,I64,c


def simple_operations():
    return [Operation(n,'post',1,push_count=2) for n in ('post_inc','post_dec')]+[
        Operation('check_ctor_return','constructor_result',1,push_count=2,service='ctor_return_error'),
        Operation('check_ctor','constructor_guard',0,push_count=0,service='not_ctor'),
        Operation('throw','throw',1,push_count=0)]


def describe_simple(spec):
    g=Builder(spec)
    if spec.family=='throw':g.end('throw_value',g.move_operand(g.inputs[0]));return g.build()
    slow=g.block('semantic_slow')
    if spec.family=='post':
        g.guard(g.tag_in(g.inputs[0],{0}),slow)
        value=g.read(g.inputs[0],'int')
        result,overflow=g.checked('add' if spec.name=='post_inc' else 'sub',value,c(1,I32))
        g.guard(g.compare('eq',overflow,c(False,I1)),slow)
        g.finish(result)
    elif spec.family=='constructor_result':
        g.guard(g.tag_in(g.inputs[0],{-1,3}),slow)
        g.finish(g.tag_in(g.inputs[0],{3}))
    else:
        tag=g.emit('state_scalar',I64,field='new_target_tag')
        g.guard(g.compare('ne',tag,c(3)),slow)
        g.end('guard_noop')
    g.at(slow).slow()
    return g.build()
