"""Guarded composition: get_var_ref; integer <=; if_false8.

The speculative entry borrows the captured value and preserves the existing
cached owner on every miss. A hit consumes only a proven int and shares the
ordinary branch poll/dispatch boundary. The original producer is its fallback.
"""
from dataclasses import replace
from pathlib import Path
import re
from ir import Builder,JSValue,FrameRoot,I1,I8,I16,I32,I64,BYTECODE,c
from operations import Operation,COMPARISONS

NAMES=('get_var_ref','get_var_ref0','get_var_ref1','get_var_ref2','get_var_ref3','get_var_ref_check')
TAIL=(Operation('lte','numeric'),Operation('if_false8','flow',1,push_count=0,decoder='i8',service='truthy'))
OPCODES={name:n for n,name in enumerate(re.findall(r'^(?:DEF|IC)\(\s*(\w+),',
          (Path(__file__).resolve().parents[2]/'quickjs-opcode.h').read_text(),re.M))}


def original(name):
    fixed=int(name[-1]) if name[-1].isdigit() else None
    return Operation(name,'checked_producer' if name.endswith('_check') else 'producer',0,
                     bank='var_refs',decoder=None if fixed is not None else 'u16',fixed_index=fixed,
                     service='tdz' if name.endswith('_check') else None)


def candidate(spec):return spec.name in NAMES and spec==original(spec.name)


def composed(spec):
    depth=needed=0
    for op in (spec,*TAIL):
        needed=max(needed,op.pop-depth)
        depth+=op.push-op.pop
    return replace(spec,family='fusion',pop=needed,push_count=needed+depth)


def valid(program):
    return (program.spec.name in NAMES and program.entry_abi=='fusion' and
            program.spec==composed(original(program.spec.name)))


def window(spec):return sum(1+op.pc_advance for op in (original(spec.name),*TAIL))-1


def describe(spec):
    g=Builder(composed(spec),entry_abi='fusion')
    miss=g.block('unfused_producer')
    pc=g.emit('fusion_pc',BYTECODE)
    prefix=spec.pc_advance
    first=g.emit('fusion_peek',I8,pc,offset=prefix)
    g.guard(g.compare('eq',first,c(OPCODES['lte'],I8)),miss)
    g.guard(g.tag_in(g.inputs[0],{0}),miss)
    second=g.emit('fusion_peek',I8,pc,offset=prefix+1)
    g.guard(g.compare('eq',second,c(OPCODES['if_false8'],I8)),miss)
    index=g.cast('zext',g.emit('fusion_peek',I16,pc,offset=0),I64) if spec.decoder else c(spec.fixed_index)
    value=g.load_value(g.frame_slot('var_refs',index),FrameRoot('var_refs'))
    g.guard(g.compare('eq',value.tag,c(0)),miss)
    condition=g.compare(COMPARISONS['lte'][0],g.read(g.inputs[0],'int'),g.cast('trunc',value.payload,I32))
    fallthrough,taken=g.block('fused_fallthrough'),g.block('fused_taken')
    g.branch(condition,fallthrough,taken)
    g.at(fallthrough).end('fusion_branch',c(prefix+3),value,taken=False)
    g.at(taken)
    offset=g.cast('sext',g.emit('fusion_peek',I8,pc,offset=prefix+2),I64)
    g.end('fusion_branch',g.binary('add',c(prefix+2),offset),value,taken=True)
    g.at(miss).end('fusion_miss')
    return g.build()


def edge_dominates(program,target,predecessor,truth=True):
    pending=[program.entry];seen=set()
    while pending:
        b=pending.pop()
        if b in seen:continue
        if b is target:return False
        seen.add(b);t=b.terminator
        successors=t.args[1:] if t.op=='branch' else t.args if t.op=='jump' else ()
        for n,successor in enumerate(successors):
            if b is predecessor and n==int(not truth):continue
            pending.append(successor)
    return True


def guarded(program,b,predicate,definitions,dom):
    for predecessor in dom[b]:
        t=predecessor.terminator
        if t.op!='branch' or t.args[0].constant:continue
        d=definitions[t.args[0].id][2]
        if predicate(d) and edge_dominates(program,b,predecessor):return True
    return False


def verify_instruction(program,b,i,fail,definitions,dom):
    if not valid(program):fail(b,'undeclared captured branch composition')
    if i.op=='fusion_pc':
        if i.args or i.result.type!=BYTECODE:fail(b,'invalid fusion PC capability')
        return
    if len(i.args)!=1 or i.args[0].constant or definitions[i.args[0].id][2].op!='fusion_pc':
        fail(b,'fusion probe requires its original PC capability')
    offset=i.attrs.get('offset');prefix=original(program.spec.name).pc_advance
    if ((i.result.type,offset) not in [(I8,n) for n in range(prefix,prefix+3)]+([(I16,0)] if prefix else [])):
        fail(b,'fusion probe exceeds its declared bytecode window')
    # Reads follow exactly the existing threaded dispatch contract: the
    # producer reaches its next opcode; only a matched LTE reaches the next
    # opcode, and only a matched IF_FALSE8 reaches its signed operand. No
    # general bytecode pointer or out-of-order lookahead is admitted.
    previous='lte' if offset==prefix+1 else 'if_false8' if offset==prefix+2 else None
    if previous:
        expected=prefix if previous=='lte' else prefix+1
        def matches(d):
            if d.op!='compare' or d.attrs['predicate']!='eq' or d.args[1]!=c(OPCODES[previous],I8):return False
            origin=definitions.get(d.args[0].id) if not d.args[0].constant else None
            return origin and origin[2].op=='fusion_peek' and origin[2].args==i.args and origin[2].attrs['offset']==expected
        if not guarded(program,b,matches,definitions,dom):fail(b,'fusion bytecode read requires its preceding opcode guard edge')


def verify_terminal(program,b,t,fail,definitions,dom):
    if not valid(program):fail(b,'undeclared captured branch completion')
    if t.op=='fusion_miss':
        if t.args:fail(b,'fusion miss must preserve its original entry')
        return
    if len(t.args)!=2 or t.args[0].type!=I64 or not isinstance(t.args[1],JSValue):fail(b,'invalid fused branch arguments')
    value=t.args[1]
    if value.ownership!='borrowed' or value.dependencies!=frozenset(['frame.var_refs']):
        fail(b,'fused branch must borrow its original captured slot')
    if not guarded(program,b,lambda d:d.op=='compare' and d.attrs['predicate']=='eq' and
                   d.args==(value.tag,c(0)),definitions,dom):
        fail(b,'fused branch requires a captured integer guard edge')
    def origin(v):return definitions[v.id][2] if not v.constant else None
    for name,delta in (('lte',0),('if_false8',1)):
        def matches(d):
            if d.op!='compare' or d.attrs['predicate']!='eq' or d.args[1]!=c(OPCODES[name],I8):return False
            peek=origin(d.args[0])
            return peek and peek.op=='fusion_peek' and peek.attrs['offset']==original(program.spec.name).pc_advance+delta
        if not guarded(program,b,matches,definitions,dom):fail(b,'fused branch requires the exact opcode guard edge')
    prefix=original(program.spec.name).pc_advance
    displacement=t.args[0]
    if t.attrs.get('taken'):
        add=origin(displacement)
        ext=origin(add.args[1]) if add and add.op=='add' and add.args[0]==c(prefix+2) else None
        peek=origin(ext.args[0]) if ext and ext.op=='sext' else None
        if not peek or peek.op!='fusion_peek' or peek.attrs['offset']!=prefix+2:fail(b,'fused branch target must use the original signed offset')
    elif displacement!=c(prefix+3):fail(b,'fused fallthrough must skip exactly the composed bytecodes')
