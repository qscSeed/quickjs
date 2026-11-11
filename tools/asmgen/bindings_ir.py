"""Initialized closure cells and metadata/global binding resolution in IR."""
from operations import Operation
from ir import Builder,FrameRoot,I1,I32,I64,SLOT,c,JSValue


NAMES=('get_var','get_var_undef','put_var','put_var_init')
ERRORS=('uninitialized','readonly','undefined')


def binding_operations():
    return [Operation(n,'binding',int(n.startswith('put')),push_count=int(n.startswith('get')),
                      bank='var_refs',decoder='u16') for n in NAMES]


def phases(spec):return ('info','has','strict','set') if spec.pop else ('info','get')


def index(g):return g.emit('binding_index',I32)


def call(g,role,idx,*args):g.end('binding_call',idx,*args,role=role)


def describe_binding(spec,phase=''):
    g=Builder(spec,entry_abi='binding_value' if phase=='get' else 'binding_info' if phase=='info'
              else 'binding_int' if phase else 'stack')
    g.phase=phase
    if not phase:
        idx=g.decode('u16')
        if spec.pop:call(g,'info',idx)
        else:
            pointer=g.frame_slot('var_refs',g.cast('zext',idx,I64))
            value=g.load_value(pointer,FrameRoot('var_refs'))
            referenced,primitive=g.block('reference_cell'),g.block('primitive_cell')
            # A reference tag is negative, so it cannot be the positive TDZ
            # marker. Expose the disjoint cases before retain; LLVM can remove
            # the redundant TDZ/RC checks on the corresponding paths.
            g.branch(g.compare('slt',value.tag,c(0)),referenced,primitive)
            g.at(referenced).finish(g.retain(value))
            g.at(primitive)
            initialized,special=g.block('initialized_cell'),g.block('uninitialized_cell')
            g.branch(g.compare('ne',value.tag,c(4)),initialized,special)
            g.at(initialized).finish(g.retain(value))
            g.at(special);call(g,'info',idx)
    elif phase=='get':
        result=JSValue(g.emit('runtime_lane',I64,lane=0),g.emit('runtime_lane',I64,lane=1),'runtime','service.result')
        error=g.block('get_exception');g.guard(g.emit('runtime_ok',I1),error)
        g.finish(result);g.at(error).end('binding_raise')
    elif phase=='info':
        flags=g.emit('binding_flags',I64)
        if not spec.pop:
            lexical=g.compare('ne',g.binary('and',flags,c(4)),c(0))
            error,global_get=g.block('lexical_TDZ'),g.block('global_get')
            g.branch(lexical,error,global_get)
            g.at(error);call(g,'uninitialized',index(g))
            g.at(global_get);call(g,'get',index(g),c(int(spec.name=='get_var'),I32))
        else:
            pointer=g.emit('binding_slot',SLOT)
            g.borrow_roots.add(FrameRoot('var_refs').owner)
            previous=g.load_value(pointer,FrameRoot('var_refs'))
            ordinary=g.binary('and',g.compare('ne',previous.tag,c(4)),g.compare('eq',g.binary('and',flags,c(1)),c(0)))
            store,special=g.block('install_cell'),g.block('special_binding')
            g.branch(ordinary,store,special)
            g.at(special)
            lexical,global_set=g.block('lexical_binding'),g.block('global_binding')
            g.branch(g.compare('ne',g.binary('and',flags,c(2)),c(0)),lexical,global_set)
            g.at(global_set);call(g,'has',index(g))
            g.at(lexical)
            if spec.name=='put_var_init':g.jump(store)
            else:
                tdz,readonly=g.block('lexical_TDZ'),g.block('readonly_binding')
                g.branch(g.compare('eq',previous.tag,c(4)),tdz,readonly)
                g.at(tdz);call(g,'uninitialized',index(g))
                g.at(readonly);call(g,'readonly',index(g))
            g.at(store).write_frame(pointer,g.move_operand(g.inputs[0]))
    elif phase=='has':
        result=g.emit('runtime_result',I32)
        error=g.block('lookup_exception');g.guard(g.compare('sge',result,c(0,I32)),error)
        present,absent=g.block('present'),g.block('absent')
        g.branch(g.compare('ne',result,c(0,I32)),present,absent)
        g.at(present);call(g,'set',index(g),g.move_operand(g.inputs[0]))
        g.at(absent);call(g,'strict',index(g))
        g.at(error).end('binding_raise')
    elif phase=='strict':
        strict=g.emit('runtime_result',I32)
        error,store=g.block('undefined_name'),g.block('sloppy_global_set')
        g.branch(g.compare('ne',strict,c(0,I32)),error,store)
        g.at(error);call(g,'undefined',index(g))
        g.at(store);call(g,'set',index(g),g.move_operand(g.inputs[0]))
    elif phase=='set':g.end('binding_set_finish',g.emit('runtime_result',I32))
    return g.build()


def verify_instruction(program,b,i,fail):
    if program.spec.family!='binding' or not program.phase:fail(b,'binding result requires its declared continuation')
    if i.args:fail(b,'binding result cannot substitute an argument')
    if i.op=='binding_index':
        if program.phase not in ('info','has','strict') or i.result.type!=I32:fail(b,'binding index is not live at this continuation')
    elif program.phase!='info' or i.result.type!=(SLOT if i.op=='binding_slot' else I64):fail(b,'binding metadata ABI type mismatch')


def verify_terminal(program,b,t,fail):
    if program.spec.family!='binding':fail(b,'undeclared binding boundary')
    if t.op=='binding_call':
        role=t.attrs.get('role')
        allowed={'':{'info'},'info':{'get','has',*ERRORS},'has':{'set','strict'},'strict':{'set','undefined'}}
        if role not in allowed.get(program.phase,set()) or not t.args or t.args[0].type!=I32:fail(b,'binding service differs from its phase contract')
        if role=='get':
            if len(t.args)!=2 or t.args[1].type!=I32 or not t.args[1].constant or t.args[1].literal!=int(program.spec.name=='get_var'):fail(b,'global lookup existence policy differs from descriptor')
        elif role=='set':
            if len(t.args)!=2 or not isinstance(t.args[1],JSValue) or t.args[1].ownership!='input' or t.args[1].token!='input.0':fail(b,'global setter must take its original input owner')
        elif len(t.args)!=1:fail(b,'binding C ABI argument mismatch')
    elif t.op=='binding_set_finish':
        if program.phase!='set' or len(t.args)!=1 or t.args[0].type!=I32:fail(b,'global setter completion requires its integer status')
    elif t.op=='binding_raise' and (not program.phase or t.args):fail(b,'binding exception requires a runtime result')
