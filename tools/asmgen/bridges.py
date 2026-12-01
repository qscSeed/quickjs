"""Emit only the explicit threaded-VM / C-runtime boundary assembly."""
from frames import publish_state



def flow_tail(op,mode,apple,cached,output_cached,trace=False,delta=0,immediate=None,poll=False):
    """Audited dispatch/poll ABI. Branch selection is already done in IR."""
    prefix='_' if apple else ''
    text=['add x20, x20, x10' if immediate is None else f'add x20, x20, #{immediate}']
    if delta:text.append(f'{"add" if delta>0 else "sub"} x21, x21, #{abs(delta)}')
    if poll:return text+[f'b {prefix}qjs_bc_poll_{mode}_{op.name}']
    if trace:dispatch=[f'b {prefix}qjs_bc_trace_{op.name}']
    else:
        opcode='w9' if cached else 'w23'
        table='x23' if output_cached else 'x22'
        dispatch=[f'ldrb {opcode}, [x20], #1',f'ldr x9, [{table}, {opcode}, uxtw #3]','br x9']
    return text+dispatch


def generate(operations,apple,cached,trace=False,natives=(),inline_calls=False):
    prefix='_' if apple else ''
    def symbol(name):return prefix+name
    def export(name,target=None):
        name=symbol(name)
        lines=[f'.global {name}',f'.private_extern {name}' if apple else f'.hidden {name}']
        if apple:lines.append(f'.alt_entry {name}')
        lines.append(f'.set {name}, {target}' if target else name+':')
        return '\n'.join(lines)+'\n'
    def dispatch():return '    NEXT_CACHED\n' if cached else '    NEXT\n'
    def commit(op,inbound):
        if cached:
            if op.keep:
                text='    stp x4, x5, [x21, #-16]\n' if inbound else ''
                return text+'    add x21, x21, #16\n'+dispatch()
            return dispatch()
        return ('    stp x0, x1, [x21], #16\n' if op.keep else '    stp x0, x1, [x21, #-16]\n')+dispatch()
    text=['/* Generated handler entry aliases and explicit C bridges. */\n']
    if cached and any(op.name=='if_false8' for op in operations):
        from captured_branch import NAMES,OPCODES
        if any(op.name in NAMES for op in operations):
            for name in ('lte','if_false8'):
                text.append(f'.if OP_{name} != {OPCODES[name]}\n.error "handler opcode registry mismatch: {name}"\n.endif\n')
    from native_backend import bridges as native_bridges
    from native_ir import symbol as native_symbol
    text.append(native_bridges(natives,export,symbol))
    if any(op.family=='invocation' for op in operations):
        from native_entry import bridges as entry_bridges
        text.append(entry_bridges(export,symbol))
    text.append(export('qjs_bc_native_next')+'    NEXT\n')
    from feedback_ir import bridges as feedback_bridges
    text.append(feedback_bridges(operations,export,symbol,cached))
    from transition_ir import bridges as transition_bridges
    text.append(transition_bridges(operations,export,symbol))
    text.append(export('qjs_bc_native_action','Laction'))
    text.append(export('qjs_bc_native_root_tables','Lnative_root_tables'))
    text.append(export('qjs_bc_native_root_epilogue','Lnative_root_epilogue'))
    text.append(export('qjs_bc_leave_frame','Lexit'))
    text.append(export('qjs_bc_raise','Lexception'))
    if any(op.family=='error' for op in operations):
        from error_ir import bridges as error_bridges
        text.append(error_bridges(export,symbol))
    if any(op.family=='throw' for op in operations):
        text.append(export('qjs_bc_throw_value')+publish_state()+'    CALL_C js_asm_control_throw\n    b '+symbol('qjs_bc_raise')+'\n')
    if any(op.family=='invocation' for op in operations):
        from invocation_backend import bridges as invocation_bridges
        text.append(invocation_bridges(export,cached,inline_compact=inline_calls))
    from reference_ir import NAMES as reference_names
    from reference_backend import bridges as reference_bridges
    for op in operations:
        if op.name in reference_names:text.append(reference_bridges(op,export,symbol))
        if op.family=='local_numeric':
            from local_numeric import slow_graph
            from protocol_backend import bridges as protocol_bridges,phase_name
            from generate import C
            graph=slow_graph(op,C)
            text.append(protocol_bridges(graph,export,symbol))
            text.append(export('qjs_bc_local_entry_'+op.name)+f'    sub sp, sp, #{graph.offsets()[1]}\n    mov x0, x3\n    mov x2, sp\n    b '+symbol(phase_name(op,graph.entry))+'\n')
        if op.name=='get_array_el3':
            from dataclasses import replace
            from protocol_ops import describe_protocol
            from protocol_backend import bridges as protocol_bridges
            from generate import C
            graph=describe_protocol(replace(op,family='protocol'),C)
            text.append(protocol_bridges(graph,export,symbol))
        if op.family=='protocol':
            from protocol_ops import describe_protocol,PREFIX
            from protocol_backend import bridges as protocol_bridges
            from generate import C
            text.append(protocol_bridges(describe_protocol(op,C),export,symbol))
        if op.family=='service_plan':
            from service_plans import PLANS
            if PLANS[op.name].fast_store:
                text.append(export('qjs_bc_heap_destroy_'+op.name)+'    mov x1, x4\n    mov x2, x5\n'+publish_state()+'    CALL_C js_asm_destroy_value\n    mov w0, #0\n    b '+symbol('qjs_bc_resume_service_'+op.name)+'\n')
            if PLANS[op.name].atom_slot is not None:
                from atom_backend import bridges as atom_bridges
                text.append(atom_bridges(op,export,symbol))
        if op.family=='environment':
            from environment_backend import bridges as environment_bridges
            text.append(environment_bridges(op,export,symbol))
        if op.family=='binding':
            from bindings_backend import bridges as binding_bridges
            text.append(binding_bridges(op,export,symbol))
        text.append(f'.equ HC_GENERATED_{op.name}, 1\n')
        for inbound in ((False,True) if cached else (False,)):
            mode='cached' if inbound else 'plain'
            kernel='qjs_bc_cached_'+op.name if inbound else 'qjs_asm_handler_'+op.name
            base_shuffle=('nop','dup','swap','swap2','perm3','rot3l','rot3r')
            prefixes={'local_numeric':'Larith_','numeric':'Larith_','logical':'Larith_','predicate':'Larith_','flow':'Lbase_','field':'Lprop_','indexed':'Lprop_','producer':'Lvalues_' if op.bank=='var_refs' else 'Lbase_','store':'Lvalues_',
                      'shuffle':'Lbase_' if op.name in base_shuffle else 'Lvalues_'}
            prefixes.update({'checked_producer':'Lbind_','checked_store':'Lbind_','clear_frame':'Lvalues_',
                             'marker':'Lbase_','return':'Lbase_','ret':'Lbase_'})
            prefixes.update({'runtime':'Lcontrol_' if op.name in ('invalid','fclosure','fclosure8','rest') else 'Lprop_',
                             'runtime_stack':'Liter_','runtime_guard':'Liter_','suspend':'Lcontrol_','sentinel':'Lcontrol_'})
            prefixes.update({'post':'Larith_','constructor_guard':'Lcontrol_','constructor_result':'Lcontrol_','throw':'Lcontrol_'})
            if op.name in ('define_class','define_class_computed'):prefixes['runtime_stack']='Lprop_'
            if op.family=='protocol':prefixes['protocol']=PREFIX[op.name]
            if op.family=='error':prefixes['error']='Lcontrol_'
            if op.family=='environment':prefixes['environment']='Lcontrol_'
            if op.family=='binding':prefixes['binding']='Lbind_'
            if op.family=='invocation':prefixes['invocation']='Lcontrol_'
            if op.family=='service_plan':prefixes['service_plan']='Lcontrol_' if op.name in ('regexp','get_super','import','add_brand','check_brand','using_check') else 'Lprop_'
            local='Lcache_'+op.name if inbound else prefixes[op.family]+op.name
            text.append(f'.macro LLVM_{"cache" if inbound else "plain"}_{op.name}\n.set {local}, {symbol(kernel)}\n')
            if op.family in ('runtime','runtime_guard','runtime_stack','service_plan') and (op.family!='service_plan' or PLANS[op.name].atom_slot is None):
                from runtime_ir import SERVICES
                service=SERVICES[op.service]
                text.append(export(f'qjs_bc_service_{mode}_{op.name}'))
                text.append(publish_state())
                text.append('    CALL_C '+service.symbol+'\n')
                text.append('    b '+symbol('qjs_bc_raise' if service.result=='error' else 'qjs_bc_resume_service_'+op.name)+'\n')
            if op.family=='service_plan' and not inbound:
                from service_plans import PLANS
                if PLANS[op.name].zero_error:
                    text.append(export('qjs_bc_plan_error_'+op.name)+publish_state()+'    CALL_C '+PLANS[op.name].zero_error+'\n    b '+symbol('qjs_bc_raise')+'\n')
                for stage in range(1,1+len(PLANS[op.name].release)):
                    text.append(export(f'qjs_bc_release{stage}_{op.name}'))
                    text.append('    stp x0, x1, [sp, #-16]!\n    mov x1, x4\n    mov x2, x5\n'+publish_state(16)+'    CALL_C js_asm_destroy_value\n    ldp x0, x1, [sp], #16\n')
                    text.append('    b '+symbol(f'qjs_bc_resume_release{stage}_{op.name}')+'\n')
            if op.family in ('constructor_guard','constructor_result'):
                text.append(export(f'qjs_bc_slow_{mode}_{op.name}'))
                if inbound:text.append('    stp x0, x1, [x21, #-16]\n')
                text.append(publish_state()+'    CALL_C js_asm_control_'+op.service+'\n    b '+symbol('qjs_bc_raise')+'\n')
            if op.family in ('checked_producer','checked_store'):
                text.append(export(f'qjs_bc_slow_{mode}_{op.name}'))
                if inbound:text.append('    stp x0, x1, [x21, #-16]\n')
                text.append('    mov w1, w3\n'+publish_state())
                if op.service=='tdz':text.append(f'    mov w2, #{int(op.bank=="var_refs")}\n')
                text.append('    CALL_C js_asm_binding_'+op.service+'\n    b Lexception\n')
            if op.family=='ret':
                if inbound:
                    text.append(export(f'qjs_bc_slow_{mode}_{op.name}'))
                    text.append('    stp x0, x1, [x21, #-16]\n    b Lbad_ret\n')
                else:text.append(export(f'qjs_bc_slow_{mode}_{op.name}','Lbad_ret'))
            if op.family in ('flow','logical','predicate'):
                if op.service:
                    text.append(export(f'qjs_bc_slow_{mode}_{op.name}'))
                    if inbound:text.append('    stp x0, x1, [x21, #-16]\n')
                    text.append('    stp x20, x21, [sp, #JS_ASM_PC]\n    mov x0, x28\n    ldp x1, x2, [x21, #-16]\n')
                    text.append('    CALL_C js_asm_'+op.service+'\n    b '+symbol('qjs_bc_resume_int_'+op.name)+'\n')
                if op.family=='flow':
                    text.append(export(f'qjs_bc_poll_{mode}_{op.name}'))
                    preserve=inbound and op.pop==0
                    if preserve:text.append('    stp x0, x1, [x21, #-16]\n')
                    text.append(publish_state()+'    CALL_C js_asm_poll\n')
                    resume_mode='cached' if preserve else 'plain'
                    text.append('    b '+symbol(native_symbol('poll_result_'+resume_mode+'_'+op.name))+'\n')
                if op.pop:
                    text.append(export(f'qjs_bc_destroy_{mode}_{op.name}'))
                    if op.family=='flow':
                        # The condition is consumed before destruction, as in
                        # the original branch ABI. Preserve only its chosen PC
                        # displacement across C, not a dead cached owner.
                        text.append('    sub x21, x21, #16\n    str x10, [sp, #-16]!\n')
                        text.append('    mov x1, x4\n    mov x2, x5\n'+publish_state(16)+'    CALL_C js_asm_destroy_value\n    ldr x10, [sp], #16\n')
                        text.append('    mov x0, x10\n    b '+symbol(native_symbol('flow_destroyed_'+op.name))+'\n')
                    else:
                        if inbound:text.append('    stp x4, x5, [x21, #-16]\n')
                        text.append('    stp x0, x1, [sp, #-16]!\n    mov x1, x4\n    mov x2, x5\n'+publish_state(16)+'    CALL_C js_asm_destroy_value\n    ldp x0, x1, [sp], #16\n')
                        text.append(commit(op,inbound))
            elif op.family=='shuffle' and any(e.value=='release_owned_value' for e in op.input_effects):
                text.append(export(f'qjs_bc_destroy_{mode}_{op.name}'))
                if inbound:text.append('    stp x0, x1, [x21, #-16]\n')
                text.append('    mov x1, x4\n    mov x2, x5\n'+publish_state()+'    CALL_C js_asm_destroy_value\n')
                text.append('    b '+symbol('qjs_bc_resume_'+op.name)+'\n')
            elif op.name in reference_names:
                if inbound:
                    text.append(export(f'qjs_bc_slow_{mode}_{op.name}')+'    stp x0, x1, [x21, #-16]\n    b '+symbol('qjs_bc_resume_reference_'+op.name)+'\n')
            elif op.family in ('numeric','post'):
                if inbound:
                    text.append(export(f'qjs_bc_slow_{mode}_{op.name}'))
                    text.append('    stp x0, x1, [x21, #-16]\n    b Larith_slow_'+op.name+'\n')
                else:
                    text.append(export(f'qjs_bc_slow_{mode}_{op.name}','Larith_slow_'+op.name))
            elif op.family=='field':
                text.append(export(f'qjs_bc_slow_{mode}_{op.name}'))
                if inbound:text.append('    stp x0, x1, [x21, #-16]\n')
                text.append('    b '+symbol(native_symbol('property_start_'+op.name))+'\n')
                if not op.keep:
                    text.append(export(f'qjs_bc_destroy_{mode}_{op.name}'))
                    if inbound:text.append('    stp x4, x5, [x21, #-16]\n')
                    text.append('    b '+symbol(native_symbol('property_destroy_'+op.name))+'\n')
            elif op.family=='indexed' and op.name=='get_array_el3':
                text.append(export(f'qjs_bc_slow_{mode}_{op.name}'))
                if inbound:text.append('    stp x0, x1, [x21, #-16]\n')
                text.append(f'    sub sp, sp, #{graph.offsets()[1]}\n    mov x2, sp\n    b '+symbol('qjs_bc_resume_protocol_0_get_array_el3')+'\n')
            elif op.family=='indexed':
                text.append(export(f'qjs_bc_slow_{mode}_{op.name}'))
                if inbound:text.append('    stp x0, x1, [x21, #-16]\n')
                text.append('    b '+symbol(native_symbol('property_start_'+op.name))+'\n')
                if not op.keep:
                    text.append(export(f'qjs_bc_destroy_{mode}_{op.name}')+'    b '+symbol(native_symbol('property_destroy_'+op.name))+'\n')
            elif op.family in ('store','checked_store','clear_frame','binding'):
                text.append(export(f'qjs_bc_destroy_{mode}_{op.name}'))
                save=cached and op.keep
                if save:text.append('    stp x0, x1, [sp, #-16]!\n')
                text.append('    mov x1, x4\n    mov x2, x5\n'+publish_state(16 if save else 0)+'    CALL_C js_asm_destroy_value\n')
                if save:text.append('    ldp x0, x1, [sp], #16\n')
                if not op.keep and op.pop:text.append(f'    sub x21, x21, #{op.pop*16}\n')
                text.append('    NEXT_CACHED\n' if cached and op.keep else '    NEXT\n')
            if trace and not inbound:
                text.append(export('qjs_bc_trace_'+op.name)+'    NEXT\n')
            text.append('.endm\n')
    text.append('.macro CACHE_TABLE_ENTRY name\n')
    for index,op in enumerate(operations):
        text.append(f'    {".if" if index==0 else ".elseif"} OP_\\name == OP_{op.name}\n    .quad Lcache_{op.name}\n')
    text.append('    .else\n    LEGACY_CACHE_TABLE_ENTRY \\name\n    .endif\n.endm\n')
    from field_getters import bridges as getter_bridges
    text.append(getter_bridges(operations,export,symbol))
    return ''.join(text)
