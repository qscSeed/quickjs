"""Non-numeric equality and ordered boolean-result ownership completion.

Numeric entry paths stay unchanged. These continuations share one description
across stack modes. Native scratch exists only while a C destructor is active.
"""
from dataclasses import replace
from ir import Builder,InputEffect,I1,I8,I32,I64,OBJECT,c

NAMES=('eq','neq','strict_eq','strict_neq')

def phases(spec):
    return ('reference',*(['reference_value'] if spec.name.startswith('strict') else []),'reference_second','reference_commit')

def abi(phase):
    return 'reference_stack' if phase=='reference' else 'reference_raw' if phase=='reference_value' else 'reference_bool'

def release_order(phase):
    return () if phase=='reference_commit' else (0,) if phase=='reference_second' else (1,0)

def valid(program):
    s=program.spec
    return (s.family=='reference' and s.name in NAMES and s.pop==2 and s.push==1 and
            not s.decoder and program.phase in phases(s) and program.entry_abi==abi(program.phase))

def describe_reference(spec,phase='reference'):
    spec=replace(spec,family='reference');g=Builder(spec,entry_abi=abi(phase));g.phase=phase
    if phase!='reference':
        raw=g.emit('reference_result',I32 if phase=='reference_value' else I1)
        result=g.compare('ne',raw,c(0,I32)) if raw.type==I32 else raw
        if phase=='reference_value' and spec.name.endswith('neq'):result=g.binary('xor',result,c(True,I1))
        g.end('reference_finish',result);return g.build()
    rhs,lhs=g.inputs;strict=spec.name.startswith('strict');invert=spec.name.endswith('neq')
    def finish(result):
        if invert:result=g.binary('xor',result,c(True,I1))
        g.end('reference_finish',result)
    def html(operand):
        flags=g.load_field('object.htmldda',g.pointer(operand,OBJECT))
        return g.compare('ne',g.binary('and',flags,c(1,I8)),c(0,I8))
    obj,not_obj,miss=[g.block(n) for n in ('left_object','left_other','coercion')]
    g.branch(g.tag_in(lhs,{-1}),obj,not_obj);g.at(obj)
    both,other=g.block('both_objects'),g.block('object_other')
    g.branch(g.tag_in(rhs,{-1}),both,other)
    g.at(both);finish(g.compare('eq',g.read(lhs,'bits'),g.read(rhs,'bits')))
    g.at(other)
    if strict:finish(c(False,I1))
    else:
        g.guard(g.tag_in(rhs,{2,3}),miss);finish(html(lhs))
    g.at(not_obj);g.guard(g.tag_in(lhs,{2,3}),miss)
    if strict:finish(g.compare('eq',g.read(lhs,'tag'),g.read(rhs,'tag')))
    else:
        nullish,maybe_object=g.block('both_nullish'),g.block('nullish_object')
        g.branch(g.tag_in(rhs,{2,3}),nullish,maybe_object)
        g.at(nullish);finish(c(True,I1))
        g.at(maybe_object);g.guard(g.tag_in(rhs,{-1}),miss);finish(html(rhs))
    g.at(miss).end('reference_service')
    return g.build()

def verify_instruction(program,b,i,fail):
    expected=I32 if program.phase=='reference_value' else I1
    if not valid(program) or program.phase=='reference' or i.args or i.result.type!=expected:
        fail(b,'comparison result requires its declared continuation ABI')

def verify_terminal(program,b,t,fail):
    if not valid(program):fail(b,'undeclared reference comparison boundary')
    if t.op=='reference_finish':
        if len(t.args)!=1 or t.args[0].type!=I1:fail(b,'reference comparison must finish with a boolean')
    elif t.args or program.phase!='reference':fail(b,'comparison service requires both original operands')

def verify_owners(program,b,t,live,inputs,fail):
    if live!=set(inputs):fail(b,'reference comparison loses or leaks an operand owner')
    expected={program.inputs[i].owner for i in release_order(program.phase)}
    if t.op=='reference_service':expected={v.owner for v in program.inputs}
    if live!=expected:fail(b,'comparison release order differs from its continuation owner set')
    live.clear()
