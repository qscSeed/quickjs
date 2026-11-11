"""Encoded throw-error kind dispatch; named C APIs create the exception."""
from operations import Operation
from ir import Builder,I32,c

ERRORS=('readonly','redeclare','uninitialized','super','iterator','assignment')


def error_operations():return [Operation('throw_error','error',0,push_count=0,decoder='atom_u8')]


def describe_error(spec):
    g=Builder(spec);pair=g.decode('atom_u8')
    atom=g.emit('extract',I32,pair,index=0);kind=g.emit('extract',I32,pair,index=1)
    for n,role in enumerate(ERRORS):
        yes,no=g.block(role),g.block('next_kind')
        g.branch(g.compare('eq',kind,c(n,I32)),yes,no)
        g.at(yes).end('error_service',*([atom] if n<3 else []),role=role)
        g.at(no)
    g.end('error_service',kind,role='kind')
    return g.build()


def verify_terminal(program,b,t,fail):
    role=t.attrs.get('role')
    if program.spec.family!='error' or role not in (*ERRORS,'kind'):fail(b,'undeclared exception-kind service')
    count=int(role in (*ERRORS[:3],'kind'))
    if len(t.args)!=count or count and t.args[0].type!=I32:fail(b,'exception-kind ABI argument mismatch')


def bridges(export,symbol):
    return ''.join(export('qjs_bc_error_'+role)+'    stp x20, x21, [x19, #JS_ASM_PC]\n    mov x0, x19\n    CALL_C js_asm_control_error_'+role+'\n    b '+symbol('qjs_bc_raise')+'\n' for role in (*ERRORS,'kind'))
