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
