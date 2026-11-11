"""Thin C/native call boundary; constructor choices and ownership live in IR."""
from native_ir import symbol

def bridges(export):
    return (export('qjs_bc_invoke_fast_call_constructor')+
            '    stp x5, x6, [x19, #JS_ASM_SCRATCH]\n    stp x20, x21, [x19, #JS_ASM_PC]\n    mov x0, x19\n    CALL_C js_asm_prepare_base_constructor\n    b C_SYMBOL('+symbol('ctor_prepared')+')\n'+
            export('qjs_bc_invoke_slow_call_constructor')+
            '    stp x5, x6, [x19, #JS_ASM_SCRATCH]\n    b C_SYMBOL('+symbol('ctor_generic')+')\n'+
            export('qjs_bc_native_ctor_abandon')+'    b C_SYMBOL('+symbol('ctor_abandon')+')\n'+
            export('qjs_bc_native_ctor_call')+'    adr x16, Lnative_ctor_abandon\n    bl Ljs_constructor_enter\n    b C_SYMBOL('+symbol('ctor_returned')+')\nLnative_ctor_abandon:\n    b C_SYMBOL('+symbol('ctor_abandon')+')\n')
