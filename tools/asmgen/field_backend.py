"""Primitive/exotic receivers reuse the typed lookup builder in a cold IR region.

This boundary is a jump, not a C call. It keeps common ordinary-object
classification and ownership facts local to the main handler.
"""
from ir import I32
from operations import Operation,field_read


def valid(program):
    return (program.entry_abi=='field_extended' and program.phase=='extended' and
            program.spec.name in ('get_field','get_field2','get_length') and
            program.spec==Operation(program.spec.name,'field',1,keep=program.spec.name=='get_field2',length=program.spec.name=='get_length'))


def symbol(spec,cached):return 'qjs_bc_resume_extended_'+('cached_' if cached else 'plain_')+spec.name


def add(module,spec,cached):
    from backend import Function
    program=field_read(spec,module.c,module.length_atom,extended_entry=True)
    function=Function(module,program,cached,entry_name=symbol(spec,cached))
    module.functions.append(function.lower());module.manifest.append(function.manifest())
    module.source_map[function.name]=function.mapping()


def verify_terminal(program,b,t,fail,definitions):
    if (program.entry_abi!='stack' or program.spec.family!='field' or program.spec.name not in ('get_field','get_field2','get_length') or
        len(t.args)!=1 or t.args[0].type!=I32 or t.args[0].constant or
        definitions[t.args[0].id][2].op!='atom'):
        fail(b,'extended field continuation requires its original decoded atom')


def terminal(f,t):
    atom=f.assign(f.temp(),f'zext {f.typed(t.args[0])} to i64')
    bindings=[('x2',atom)]
    if f.cached:bindings += [('x0','%entry_payload'),('x1','%entry_tag')]
    f.terminal('IR_continuation',['b '+f.m.symbol(symbol(f.spec,f.cached))],bindings)
