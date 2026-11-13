"""VM frame layout, independent of a dedicated JS frame-pointer register."""


def validate(contract):
    c=contract['constants'];frame=contract['frame_abi']
    root=contract['handler_abi']['root_frame']
    if (frame['state_size']!=c['JS_ASM_ENTRY_STATE_SIZE'] or
        frame['state_base']!={'kind':'native_sp','offset':0} or
        frame['state_alignment']!=16 or frame['temporary_alignment']!=16):
        raise ValueError('invalid VM state prefix ABI')
    if (c['JS_ASM_ENTRY_SAVE_BASE']<frame['state_size'] or
        c['JS_ASM_ENTRY_SAVE_BASE']%16 or
        c['JS_ASM_ENTRY_FRAME_SIZE']!=c['JS_ASM_ENTRY_SAVE_BASE']+root['size'] or
        c['JS_ASM_ENTRY_TRANSFER']<c['JS_ASM_ENTRY_SAVE_BASE']+96 or
        c['JS_ASM_ENTRY_TRANSFER']+8>c['JS_ASM_ENTRY_FRAME_SIZE'] or
        c['JS_ASM_CHILD_SF']<frame['state_size'] or
        c['JS_ASM_CHILD_HEADER']%16):
        raise ValueError('overlapping or misaligned VM frame layout')


def policy(role):
    # The poll bridge retains eight ABI lanes below the caller state. During
    # initialization SP already names the child, while state means its parent.
    if role in ('frame_poll_result_call','frame_poll_result_ctor'):return 64,'current'
    if role in ('frame_init_call','frame_init_ctor'):return 0,'parent'
    return 0,'current'


def state_pointer(f):
    md=f.m.md('!{!"sp"}')
    bits=f.assign(f.temp(),f'call i64 @llvm.read_register.i64(metadata {md})')
    base=f.assign(f.temp(),f'inttoptr i64 {bits} to ptr')
    if f.state_source=='parent':
        slot=f.gep(base,f.m.c['JS_ASM_CHILD_SAVED_SP'])
        return f.assign(f.temp(),f'load ptr, ptr {slot}, align 8')
    return f.gep(base,f.native_stack_bytes) if f.native_stack_bytes else base


def state_argument(stack_bytes=0):
    if stack_bytes%16 or not 0<=stack_bytes<=4095:raise ValueError('invalid bridge stack displacement')
    return f'    add x0, sp, #{stack_bytes}\n' if stack_bytes else '    mov x0, sp\n'


def publish_state(stack_bytes=0,context=False):
    return (f'    stp x20, x21, [sp, #{stack_bytes}]\n'+
            ('    mov x0, x28\n' if context else state_argument(stack_bytes)))
