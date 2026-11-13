"""Lower bounded bytecode probes and reuse the branch completion ABI."""
from captured_branch import describe,TAIL


def fallback(name):return 'qjs_bc_resume_unfused_cached_'+name


def add(module,program):
    from backend import Function
    for p,name in ((describe(program.spec),'qjs_bc_cached_'+program.spec.name),
                   (program,fallback(program.spec.name))):
        f=Function(module,p,True,resume=p is program,entry_name=name)
        module.functions.append(f.lower());module.manifest.append(f.manifest())
        module.source_map[f.name]=f.mapping()


def instruction(f,i,lhs):
    pc=f.register_bases['x20']
    if i.op=='fusion_pc':
        f.assign(lhs,f'getelementptr i8, ptr {pc}, i64 0')
    else:
        pointer=f.gep(f.v(i.args[0]),i.attrs['offset'])
        f.assign(lhs,f'load {i.result.type.value}, ptr {pointer}, align 1')


def terminal(f,t):
    if t.op=='fusion_miss':
        f.terminal('fusion_miss',['b '+f.m.symbol(fallback(f.spec.name))],
                   [('x0','%entry_payload'),('x1','%entry_tag')])
    else:
        f.flow(t.args[0],branch_spec=TAIL[1],release_condition=False)
