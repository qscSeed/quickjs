"""Lower comparison cleanup to IR; retain only fixed C-call ABI bridges."""
from reference_ir import NAMES,release_order

def terminal(f,t):
    if t.op=='reference_service':
        f.terminal('comparison_service',['b '+f.m.symbol('qjs_bc_compare_service_'+f.spec.name)])
        return
    result=f.assign(f.temp(),f'zext i1 {f.v(t.args[0])} to i64')
    for slot in release_order(f.p.phase):
        operand=f.p.inputs[slot];payload=f.read(operand,'bits');tag=f.read(operand,'tag')
        label=f'compare_release_{slot}_{len(f.exits)}'
        ref=f.assign(f.temp(),f'icmp slt i64 {tag}, 0')
        f.out(f'br i1 {ref}, label %{label}, label %{label}_done');f.lines.append(label+':')
        ptr=f.assign(f.temp(),f'inttoptr i64 {payload} to ptr');countptr=f.gep(ptr,f.m.c['JS_ASM_REFCOUNT'])
        count=f.assign(f.temp(),f'load i32, ptr {countptr}, align 1')
        new=f.assign(f.temp(),f'sub i32 {count}, 1');f.out(f'store i32 {new}, ptr {countptr}, align 1')
        dead=f.assign(f.temp(),f'icmp sle i32 {new}, 0')
        f.out(f'br i1 {dead}, label %{label}_destroy, label %{label}_done');f.lines.append(label+'_destroy:')
        f.terminal('comparison_destroy',['b '+f.m.symbol(f'qjs_bc_compare_destroy_{slot}_{f.spec.name}')],
                   [('x0',result),('x4',payload),('x5',tag)])
        f.lines.append(label+'_done:')
    f.store_value('%vmsp',-32,result,'1');f.dispatch(-16)

def bridges(spec,export,symbol):
    text=[]
    text.append(export('qjs_bc_compare_service_'+spec.name))
    text.append('    stp x20, x21, [x19, #JS_ASM_PC]\n')
    if spec.name.startswith('strict'):
        text.append('    mov x0, x28\n    ldp x1, x2, [x21, #-32]\n    ldp x3, x4, [x21, #-16]\n    CALL_C js_asm_strict_compare\n')
        text.append('    b '+symbol('qjs_bc_resume_reference_value_'+spec.name)+'\n')
    else:
        text.append('    mov x0, x19\n    CALL_C js_asm_arith_'+spec.name+'\n    ldr x21, [x19, #JS_ASM_SP]\n    cbnz w0, Laction\n    sub x21, x21, #16\n    NEXT\n')
    for slot,phase in ((1,'reference_second'),(0,'reference_commit')):
        text.append(export(f'qjs_bc_compare_destroy_{slot}_{spec.name}'))
        text.append('    stp x0, x1, [sp, #-16]!\n    mov x1, x4\n    mov x2, x5\n    stp x20, x21, [x19, #JS_ASM_PC]\n    mov x0, x19\n    CALL_C js_asm_destroy_value\n    ldp x0, x1, [sp], #16\n')
        text.append('    b '+symbol('qjs_bc_resume_'+phase+'_'+spec.name)+'\n')
    return ''.join(text)
