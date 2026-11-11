"""Receiver boxing and special environment objects, with typed C borrows."""
from operations import Operation
from ir import Builder,FrameRoot,JSValue,I1,I32,I64,SLOT,c

PHASES={'push_this':('strict','box','global'),
        'special_object':('arguments','mapped','function','home','nullproto','importmeta')}
SERVICES={'strict':'js_asm_control_strict_this','box':'js_asm_control_to_object',
          'global':'js_asm_control_global_object','arguments':'js_asm_control_arguments',
          'mapped':'js_asm_control_mapped_arguments','function':'js_asm_control_current_function',
          'home':'js_asm_control_home_object','nullproto':'js_asm_control_null_proto',
          'importmeta':'js_asm_control_import_meta','bad':'js_asm_control_bad_special'}
BORROWS={'global':'environment.global','home':'environment.home','function':'environment.function'}


def environment_operations():
    return [Operation('push_this','environment',0),Operation('special_object','environment',0,decoder='u8')]


def abi(phase):
    return 'environment_int' if phase=='strict' else 'environment_pointer' if phase=='function' else 'environment_borrow' if phase in BORROWS else 'environment_value'


def state_value(g,name):
    pointer=g.emit('state_slot',SLOT,field=name)
    root=FrameRoot('state.'+name);g.borrow_roots.add(root.owner)
    return g.load_value(pointer,root)


def result_lanes(g):return g.emit('runtime_lane',I64,lane=0),g.emit('runtime_lane',I64,lane=1)


def describe_environment(spec,phase=''):
    g=Builder(spec,entry_abi=abi(phase) if phase else 'stack');g.phase=phase
    if phase in BORROWS:
        root=FrameRoot(BORROWS[phase]);g.borrow_roots.add(root.owner)
        if phase=='function':value=g.load_value(g.emit('environment_pointer',SLOT),root)
        else:value=JSValue(*result_lanes(g),'borrowed',dependencies=frozenset([root.owner]))
        g.finish(g.retain(value))
    elif phase and phase!='strict':
        value=JSValue(*result_lanes(g),'runtime','service.result')
        if spec.name=='special_object':g.end('environment_finish',value)
        else:
            error=g.block('boxing_exception');g.guard(g.emit('runtime_ok',I1),error)
            g.finish(value);g.at(error).end('environment_raise')
    elif spec.name=='push_this':
        receiver=state_value(g,'this')
        own,convert=g.block('already_receiver'),g.block('coerce_receiver')
        if phase=='strict':
            strict=g.emit('runtime_result',I32)
            g.branch(g.compare('ne',strict,c(0,I32)),own,convert)
        else:g.branch(g.compare('eq',receiver.tag,c(-1)),own,convert)
        g.at(own).finish(g.retain(receiver))
        g.at(convert)
        if not phase:g.end('environment_call',role='strict')
        else:
            global_object,box=g.block('global_receiver'),g.block('box_receiver')
            nullish=g.binary('or',g.compare('eq',receiver.tag,c(2)),g.compare('eq',receiver.tag,c(3)))
            g.branch(nullish,global_object,box)
            g.at(global_object).end('environment_call',role='global')
            g.at(box).end('environment_call',receiver,role='box')
    else:
        kind=g.decode('u8')
        for value,role in enumerate(('arguments','mapped','function','new_target','home','nullproto','importmeta')):
            yes,no=g.block('special_'+role),g.block('next_special')
            g.branch(g.compare('eq',kind,c(value,I32)),yes,no)
            g.at(yes)
            if role=='new_target':g.finish(g.retain(state_value(g,'new_target')))
            else:g.end('environment_call',role=role)
            g.at(no)
        g.end('environment_call',role='bad')
    return g.build()


def verify_instruction(program,b,i,fail):
    if program.spec.family!='environment' or program.phase!='function' or i.args or i.result.type!=SLOT:fail(b,'environment pointer requires the current-function result ABI')


def verify_terminal(program,b,t,fail):
    if program.spec.family!='environment':fail(b,'undeclared environment operation')
    if t.op=='environment_call':
        allowed={'push_this':{'':{'strict'},'strict':{'box','global'}},'special_object':{'':set(SERVICES)-{'strict','box','global'}}}
        role=t.attrs.get('role')
        if role not in allowed[program.spec.name].get(program.phase,set()):fail(b,'environment service differs from its phase')
        if role=='box':
            if len(t.args)!=1 or not isinstance(t.args[0],JSValue) or t.args[0].ownership!='borrowed' or t.args[0].dependencies!=frozenset([FrameRoot('state.this').owner]):fail(b,'receiver boxing requires its rooted state borrow')
        elif t.args:fail(b,'unexpected environment service argument')
    elif t.op=='environment_finish':
        if program.spec.name!='special_object' or program.entry_abi!='environment_value' or len(t.args)!=1 or not isinstance(t.args[0],JSValue):fail(b,'special-object completion requires its owned runtime result')
    elif t.op=='environment_raise' and (t.args or program.entry_abi!='environment_value'):fail(b,'environment exception requires a C value result')


def verify_owners(program,b,t,live,inputs,facts,check_owner,fail):
    if t.op=='environment_finish':
        check_owner(b,t.args[0])
        if t.args[0].ownership!='runtime' or live!={'service.result'}:fail(b,'special-object completion must transfer its sole C result')
    elif t.op=='environment_raise':
        if facts[-1]!={6} or live!={'service.result'}:fail(b,'boxing exception must prove its exception result')
    elif live:fail(b,'environment service cannot leak a retained temporary')
    live.clear()
