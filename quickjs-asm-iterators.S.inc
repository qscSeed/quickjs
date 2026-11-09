/* x29 is the fixed js_asm_run frame base; native temporary pushes do not
 * change CFA. Keep root-frame CFA for the following included handlers. */
.cfi_def_cfa x29, 128
HIDDEN js_asm_iter_bad_nip
HIDDEN js_asm_iter_bad_object
HIDDEN js_asm_iter_close
HIDDEN js_asm_iter_for_await_of_next
HIDDEN js_asm_iter_for_await_of_start
HIDDEN js_asm_iter_for_in_next
HIDDEN js_asm_iter_for_in_start
HIDDEN js_asm_iter_for_of_next
HIDDEN js_asm_iter_for_of_start
HIDDEN js_asm_iter_iterator_get_value_done
HIDDEN js_asm_iter_stack_base
HIDDEN js_asm_rt_atom_value
HIDDEN js_asm_rt_call
HIDDEN js_asm_rt_call_free
HIDDEN js_asm_rt_delete_nothrow
HIDDEN js_asm_rt_get
HIDDEN js_asm_rt_has
HIDDEN js_asm_rt_return_method
HIDDEN js_asm_rt_set
HIDDEN js_asm_rt_strict
HIDDEN js_asm_rt_throw_method
HIDDEN js_asm_rt_undefined_ref
HIDDEN js_asm_rt_unscopable
/* Native with-environment branching and iterator protocol handlers. */


Liter_with_get_var:
    ldr w9, [JS_ASM_REG_PC]
    ldrsw x10, [JS_ASM_REG_PC, #4]
    ldrb w11, [JS_ASM_REG_PC, #8]
    add x10, JS_ASM_REG_PC, x10
    add x10, x10, #4
    str x10, [sp, #-32]!
    str w9, [sp, #8]
    str w11, [sp, #12]
    add JS_ASM_REG_PC, JS_ASM_REG_PC, #9
    mov w3, w9
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    PROPS_CALL js_asm_rt_has
    tbnz w0, #31, Liter_with_get_var_error
    cbz w0, Liter_with_get_var_missing
    ldr w9, [sp, #12]
    cbz w9, Liter_with_get_var_matched
    ldr w3, [sp, #8]
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    PROPS_CALL js_asm_rt_unscopable
    tbnz w0, #31, Liter_with_get_var_error
    cbnz w0, Liter_with_get_var_missing
Liter_with_get_var_matched:
    ldr w3, [sp, #8]
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    PROPS_CALL js_asm_rt_has
    tbnz w0, #31, Liter_with_get_var_error
    cbnz w0, Liter_with_get_var_access
    PROPS_CALL js_asm_rt_strict
    cbnz w0, Liter_with_get_var_undefined
    mov x0, #0
    mov x1, #3
    b Liter_with_get_var_value
Liter_with_get_var_access:
    ldr w3, [sp, #8]
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    mov x4, x1
    mov x5, x2
    PROPS_CALL js_asm_rt_get
    cmp x1, #6
    b.eq Liter_with_get_var_error
Liter_with_get_var_value:
    stp x0, x1, [sp, #16]
    PROPS_FREE -16
    ldp x0, x1, [sp, #16]
    stp x0, x1, [JS_ASM_REG_SP, #-16]
    ldr JS_ASM_REG_PC, [sp]
    add sp, sp, #32
    NEXT
Liter_with_get_var_missing:
    PROPS_FREE -16
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    add sp, sp, #32
    NEXT
Liter_with_get_var_undefined:
    ldr w1, [sp, #8]
    PROPS_CALL js_asm_rt_undefined_ref
Liter_with_get_var_error:
    add sp, sp, #32
    b Lexception

Liter_with_put_var:
    ldr w9, [JS_ASM_REG_PC]
    ldrsw x10, [JS_ASM_REG_PC, #4]
    ldrb w11, [JS_ASM_REG_PC, #8]
    add x10, JS_ASM_REG_PC, x10
    add x10, x10, #4
    str x10, [sp, #-32]!
    str w9, [sp, #8]
    str w11, [sp, #12]
    add JS_ASM_REG_PC, JS_ASM_REG_PC, #9
    mov w3, w9
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    PROPS_CALL js_asm_rt_has
    tbnz w0, #31, Liter_with_put_var_error
    cbz w0, Liter_with_put_var_missing
    ldr w9, [sp, #12]
    cbz w9, Liter_with_put_var_matched
    ldr w3, [sp, #8]
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    PROPS_CALL js_asm_rt_unscopable
    tbnz w0, #31, Liter_with_put_var_error
    cbnz w0, Liter_with_put_var_missing
Liter_with_put_var_matched:
    ldr w3, [sp, #8]
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    PROPS_CALL js_asm_rt_has
    tbnz w0, #31, Liter_with_put_var_error
    cbnz w0, Liter_with_put_var_access
    PROPS_CALL js_asm_rt_strict
    cbnz w0, Liter_with_put_var_undefined
Liter_with_put_var_access:
    ldr w3, [sp, #8]
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    ldp x4, x5, [JS_ASM_REG_SP, #-32]
    mov x6, x1
    mov x7, x2
    PROPS_CALL js_asm_rt_set
    str w0, [sp, #16]
    PROPS_FREE -16
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #32
    ldr w0, [sp, #16]
    tbnz w0, #31, Liter_with_put_var_error
    ldr JS_ASM_REG_PC, [sp]
    add sp, sp, #32
    NEXT
Liter_with_put_var_missing:
    PROPS_FREE -16
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    add sp, sp, #32
    NEXT
Liter_with_put_var_undefined:
    ldr w1, [sp, #8]
    PROPS_CALL js_asm_rt_undefined_ref
Liter_with_put_var_error:
    add sp, sp, #32
    b Lexception

Liter_with_delete_var:
    ldr w9, [JS_ASM_REG_PC]
    ldrsw x10, [JS_ASM_REG_PC, #4]
    ldrb w11, [JS_ASM_REG_PC, #8]
    add x10, JS_ASM_REG_PC, x10
    add x10, x10, #4
    str x10, [sp, #-32]!
    str w9, [sp, #8]
    str w11, [sp, #12]
    add JS_ASM_REG_PC, JS_ASM_REG_PC, #9
    mov w3, w9
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    PROPS_CALL js_asm_rt_has
    tbnz w0, #31, Liter_with_delete_var_error
    cbz w0, Liter_with_delete_var_missing
    ldr w9, [sp, #12]
    cbz w9, Liter_with_delete_var_matched
    ldr w3, [sp, #8]
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    PROPS_CALL js_asm_rt_unscopable
    tbnz w0, #31, Liter_with_delete_var_error
    cbnz w0, Liter_with_delete_var_missing
Liter_with_delete_var_matched:
    ldr w3, [sp, #8]
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    PROPS_CALL js_asm_rt_delete_nothrow
    tbnz w0, #31, Liter_with_delete_var_error
    str w0, [sp, #16]
    PROPS_FREE -16
    ldr w0, [sp, #16]
    mov x1, #1
    stp x0, x1, [JS_ASM_REG_SP, #-16]
    ldr JS_ASM_REG_PC, [sp]
    add sp, sp, #32
    NEXT
Liter_with_delete_var_missing:
    PROPS_FREE -16
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    add sp, sp, #32
    NEXT
Liter_with_delete_var_error:
    add sp, sp, #32
    b Lexception

Liter_with_make_ref:
    ldr w9, [JS_ASM_REG_PC]
    ldrsw x10, [JS_ASM_REG_PC, #4]
    ldrb w11, [JS_ASM_REG_PC, #8]
    add x10, JS_ASM_REG_PC, x10
    add x10, x10, #4
    str x10, [sp, #-32]!
    str w9, [sp, #8]
    str w11, [sp, #12]
    add JS_ASM_REG_PC, JS_ASM_REG_PC, #9
    mov w3, w9
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    PROPS_CALL js_asm_rt_has
    tbnz w0, #31, Liter_with_make_ref_error
    cbz w0, Liter_with_make_ref_missing
    ldr w9, [sp, #12]
    cbz w9, Liter_with_make_ref_matched
    ldr w3, [sp, #8]
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    PROPS_CALL js_asm_rt_unscopable
    tbnz w0, #31, Liter_with_make_ref_error
    cbnz w0, Liter_with_make_ref_missing
Liter_with_make_ref_matched:
    ldr w1, [sp, #8]
    PROPS_CALL js_asm_rt_atom_value
    stp x0, x1, [JS_ASM_REG_SP], #16
    ldr JS_ASM_REG_PC, [sp]
    add sp, sp, #32
    NEXT
Liter_with_make_ref_missing:
    PROPS_FREE -16
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    add sp, sp, #32
    NEXT
Liter_with_make_ref_error:
    add sp, sp, #32
    b Lexception

Liter_with_get_ref:
    ldr w9, [JS_ASM_REG_PC]
    ldrsw x10, [JS_ASM_REG_PC, #4]
    ldrb w11, [JS_ASM_REG_PC, #8]
    add x10, JS_ASM_REG_PC, x10
    add x10, x10, #4
    str x10, [sp, #-32]!
    str w9, [sp, #8]
    str w11, [sp, #12]
    add JS_ASM_REG_PC, JS_ASM_REG_PC, #9
    mov w3, w9
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    PROPS_CALL js_asm_rt_has
    tbnz w0, #31, Liter_with_get_ref_error
    cbz w0, Liter_with_get_ref_missing
    ldr w9, [sp, #12]
    cbz w9, Liter_with_get_ref_matched
    ldr w3, [sp, #8]
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    PROPS_CALL js_asm_rt_unscopable
    tbnz w0, #31, Liter_with_get_ref_error
    cbnz w0, Liter_with_get_ref_missing
Liter_with_get_ref_matched:
    ldr w3, [sp, #8]
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    PROPS_CALL js_asm_rt_has
    tbnz w0, #31, Liter_with_get_ref_error
    cbnz w0, Liter_with_get_ref_access
    mov x0, #0
    mov x1, #3
    b Liter_with_get_ref_value
Liter_with_get_ref_access:
    ldr w3, [sp, #8]
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    mov x4, x1
    mov x5, x2
    PROPS_CALL js_asm_rt_get
    cmp x1, #6
    b.eq Liter_with_get_ref_error
Liter_with_get_ref_value:
    stp x0, x1, [JS_ASM_REG_SP], #16
    ldr JS_ASM_REG_PC, [sp]
    add sp, sp, #32
    NEXT
Liter_with_get_ref_missing:
    PROPS_FREE -16
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    add sp, sp, #32
    NEXT
Liter_with_get_ref_error:
    add sp, sp, #32
    b Lexception

Liter_for_in_start:
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x1, JS_ASM_REG_SP
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_iter_for_in_start
    cbnz w0, Liter_exception
    NEXT

Liter_for_in_next:
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x1, JS_ASM_REG_SP
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_iter_for_in_next
    cbnz w0, Liter_exception
    add JS_ASM_REG_SP, JS_ASM_REG_SP, #32
    NEXT

Liter_for_of_start:
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x1, JS_ASM_REG_SP
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_iter_for_of_start
    cbnz w0, Liter_exception
    mov x9, #5
    stp xzr, x9, [JS_ASM_REG_SP, #16]
    add JS_ASM_REG_SP, JS_ASM_REG_SP, #32
    NEXT

Liter_for_await_of_start:
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x1, JS_ASM_REG_SP
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_iter_for_await_of_start
    cbnz w0, Liter_exception
    mov x9, #5
    stp xzr, x9, [JS_ASM_REG_SP, #16]
    add JS_ASM_REG_SP, JS_ASM_REG_SP, #32
    NEXT

Liter_for_of_next:
    ldrb w2, [JS_ASM_REG_PC], #1
    mov w9, #-3
    sub w2, w9, w2
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x1, JS_ASM_REG_SP
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_iter_for_of_next
    cbnz w0, Liter_exception
    add JS_ASM_REG_SP, JS_ASM_REG_SP, #32
    NEXT

Liter_for_await_of_next:
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x1, JS_ASM_REG_SP
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_iter_for_await_of_next
    cbnz w0, Liter_exception
    add JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Liter_iterator_get_value_done:
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x1, JS_ASM_REG_SP
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_iter_iterator_get_value_done
    cbnz w0, Liter_exception
    add JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Liter_iterator_check_object:
    ldur x9, [JS_ASM_REG_SP, #-8]
    cmn x9, #1
    b.eq Liter_object_ok
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_iter_bad_object
    b Liter_exception
Liter_object_ok:
    NEXT

Liter_iterator_close:
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    RELEASE_VALUE
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    ldur x9, [JS_ASM_REG_SP, #-8]
    cmp x9, #3
    b.eq Liter_close_done
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    CALL_C js_asm_iter_close
    cbnz w0, Liter_exception
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    RELEASE_VALUE
Liter_close_done:
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT

Liter_nip_catch:
    ldp x9, x10, [JS_ASM_REG_SP, #-16]!
    stp x9, x10, [sp, #-32]!
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_iter_stack_base
    str x0, [sp, #16]
Liter_nip_scan:
    ldr x9, [sp, #16]
    cmp JS_ASM_REG_SP, x9
    b.ls Liter_nip_missing
    ldur x9, [JS_ASM_REG_SP, #-8]
    cmp x9, #5
    b.eq Liter_nip_found
    ldp x1, x2, [JS_ASM_REG_SP, #-16]!
    RELEASE_VALUE
    b Liter_nip_scan
Liter_nip_found:
    ldp x9, x10, [sp], #32
    stp x9, x10, [JS_ASM_REG_SP, #-16]
    NEXT
Liter_nip_missing:
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_iter_bad_nip
    ldp x1, x2, [sp], #32
    RELEASE_VALUE
    b Lexception

Liter_iterator_next:
    ldp x1, x2, [JS_ASM_REG_SP, #-48]
    ldp x3, x4, [JS_ASM_REG_SP, #-64]
    mov w5, #1
    sub x6, JS_ASM_REG_SP, #16
    PROPS_CALL js_asm_rt_call
    cmp x1, #6
    b.eq Lexception
    PROPS_KEEP_RESULT_FREE -16
    stp x0, x1, [JS_ASM_REG_SP, #-16]
    NEXT

Liter_iterator_call:
    ldrb w9, [JS_ASM_REG_PC], #1
    str w9, [sp, #-32]!
    ldp x1, x2, [JS_ASM_REG_SP, #-64]
    tbnz w9, #0, Liter_call_throw
    PROPS_CALL js_asm_rt_return_method
    b Liter_call_method
Liter_call_throw:
    PROPS_CALL js_asm_rt_throw_method
Liter_call_method:
    cmp x1, #6
    b.eq Liter_call_error
    cmp x1, #2
    b.eq Liter_call_absent
    cmp x1, #3
    b.eq Liter_call_absent
    mov x2, x1
    mov x1, x0
    ldp x3, x4, [JS_ASM_REG_SP, #-64]
    ldr w9, [sp]
    mov w5, #1
    sub x6, JS_ASM_REG_SP, #16
    tbz w9, #1, Liter_call_apply
    mov w5, #0
    mov x6, #0
Liter_call_apply:
    PROPS_CALL js_asm_rt_call_free
    cmp x1, #6
    b.eq Liter_call_error
    stp x0, x1, [sp, #16]
    PROPS_FREE -16
    ldp x0, x1, [sp, #16]
    stp x0, x1, [JS_ASM_REG_SP, #-16]
    mov x0, #0
    b Liter_call_done
Liter_call_absent:
    mov x0, #1
Liter_call_done:
    mov x1, #1
    stp x0, x1, [JS_ASM_REG_SP], #16
    add sp, sp, #32
    NEXT
Liter_call_error:
    add sp, sp, #32
    b Lexception

Liter_exception:
    ldr JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_SP]
    b Lexception

.cfi_def_cfa x29, 128
