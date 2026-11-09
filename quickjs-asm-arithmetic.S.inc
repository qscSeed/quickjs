/* AArch64 arithmetic and comparison handlers. MIT license.
 * Included inside js_asm_run. NEXT must expand a private dispatch tail.
 * Calls only fixed semantic helpers, never an opcode interpreter.
 */
.macro ARITH_SLOW name, delta=0
Larith_slow_\name:
    .ifc \name,eq
    REFERENCE_EQUAL 0
    .endif
    .ifc \name,neq
    REFERENCE_EQUAL 1
    .endif
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_arith_\name
    ldr JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_SP]
    cbnz w0, Laction
    .if \delta < 0
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #(-\delta)
    .elseif \delta > 0
    add JS_ASM_REG_SP, JS_ASM_REG_SP, #\delta
    .endif
    NEXT
.endm

/* Preserve the boolean across finalizers, release exactly the owned operands. */
.macro ARITH_BOOL_FINISH count
    .if \count == 2
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    RELEASE_VALUE 1
Larith_bool_second\@:
    .endif
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    RELEASE_VALUE 1
Larith_bool_store\@:
    mov x9, #1
    .if \count == 2
    stp x11, x9, [JS_ASM_REG_SP, #-32]
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    .else
    stp x11, x9, [JS_ASM_REG_SP, #-16]
    .endif
    NEXT
.endm

/* Original object/null/undefined equality cases; other tags retain coercion. */
.macro REFERENCE_EQUAL invert=0, strict=0
    ldp x3, x4, [JS_ASM_REG_SP, #-32]
    ldp x5, x6, [JS_ASM_REG_SP, #-16]
    cmn x4, #1
    b.ne Lrefeq_null\@
    cmn x6, #1
    b.ne Lrefeq_obj_other\@
    cmp x3, x5
    cset w11, eq
    b Lrefeq_equal_done\@
Lrefeq_obj_other\@:
    .if \strict
    mov w11, #0
    .else
    sub x9, x6, #2
    cmp x9, #1
    b.hi Lrefeq_equal_miss\@
    ldrb w11, [x3, #JS_ASM_OBJECT_HTMLDDA]
    and w11, w11, #1
    .endif
    b Lrefeq_equal_done\@
Lrefeq_null\@:
    sub x9, x4, #2
    cmp x9, #1
    b.hi Lrefeq_equal_miss\@
    .if \strict
    cmp x4, x6
    cset w11, eq
    .else
    sub x9, x6, #2
    cmp x9, #1
    b.hi Lrefeq_null_object\@
    mov w11, #1
    b Lrefeq_equal_done\@
Lrefeq_null_object\@:
    cmn x6, #1
    b.ne Lrefeq_equal_miss\@
    ldrb w11, [x5, #JS_ASM_OBJECT_HTMLDDA]
    and w11, w11, #1
    .endif
Lrefeq_equal_done\@:
    .if \invert
    eor w11, w11, #1
    .endif
    ARITH_BOOL_FINISH 2
Lrefeq_equal_miss\@:
.endm

LLVM_plain_add
    ARITH_SLOW add, -16
LLVM_plain_sub
    ARITH_SLOW sub, -16
LLVM_plain_mul
    ARITH_SLOW mul, -16
LLVM_plain_div
    ARITH_SLOW div, -16
LLVM_plain_mod
    ARITH_SLOW mod, -16
LLVM_plain_pow
    ARITH_SLOW pow, -16
LLVM_plain_shl
    ARITH_SLOW shl, -16
LLVM_plain_sar
    ARITH_SLOW sar, -16
LLVM_plain_shr
    ARITH_SLOW shr, -16
LLVM_plain_and
    ARITH_SLOW and, -16
LLVM_plain_or
    ARITH_SLOW or, -16
LLVM_plain_xor
    ARITH_SLOW xor, -16
LLVM_plain_neg
    ARITH_SLOW neg
LLVM_plain_not
    ARITH_SLOW not
LLVM_plain_inc
    ARITH_SLOW inc
LLVM_plain_dec
    ARITH_SLOW dec
Larith_post_inc:
    ldur x9, [JS_ASM_REG_SP, #-8]
    cbnz x9, Larith_slow_post_inc
    ldur w11, [JS_ASM_REG_SP, #-16]
    adds w11, w11, #1
    b.vs Larith_slow_post_inc
    stp x11, xzr, [JS_ASM_REG_SP], #16
    NEXT
    ARITH_SLOW post_inc, 16
Larith_post_dec:
    ldur x9, [JS_ASM_REG_SP, #-8]
    cbnz x9, Larith_slow_post_dec
    ldur w11, [JS_ASM_REG_SP, #-16]
    subs w11, w11, #1
    b.vs Larith_slow_post_dec
    stp x11, xzr, [JS_ASM_REG_SP], #16
    NEXT
    ARITH_SLOW post_dec, 16
LLVM_plain_plus
    ARITH_SLOW plus
Larith_lnot:
    ldur x9, [JS_ASM_REG_SP, #-8]
    cmp x9, #3
    b.hi Ltruthy_lnot
    ldur w11, [JS_ASM_REG_SP, #-16]
    cmp w11, #0
    cset w11, eq
    stur x11, [JS_ASM_REG_SP, #-16]
    mov x9, #1
    stur x9, [JS_ASM_REG_SP, #-8]
    NEXT
Larith_slow_lnot:
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_CONTEXT
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    CALL_C js_asm_truthy
    eor w11, w0, #1
    ARITH_BOOL_FINISH 1
LLVM_plain_lt
    ARITH_SLOW lt, -16
LLVM_plain_lte
    ARITH_SLOW lte, -16
LLVM_plain_gt
    ARITH_SLOW gt, -16
LLVM_plain_gte
    ARITH_SLOW gte, -16
LLVM_plain_eq
    ARITH_SLOW eq, -16
LLVM_plain_neq
    ARITH_SLOW neq, -16
LLVM_plain_strict_eq
Larith_slow_strict_eq:
    REFERENCE_EQUAL 0, 1
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_CONTEXT
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    CALL_C js_asm_strict_compare
    mov w11, w0
    ARITH_BOOL_FINISH 2
LLVM_plain_strict_neq
Larith_slow_strict_neq:
    REFERENCE_EQUAL 1, 1
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_CONTEXT
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
    ldp x3, x4, [JS_ASM_REG_SP, #-16]
    CALL_C js_asm_strict_compare
    eor w11, w0, #1
    ARITH_BOOL_FINISH 2
Larith_is_undefined_or_null:
    ldur x9, [JS_ASM_REG_SP, #-8]
    sub x10, x9, #2
    cmp x10, #1
    cset w11, ls
Larith_finish_is_undefined_or_null:
    ARITH_BOOL_FINISH 1
Larith_is_undefined:
    ldur x9, [JS_ASM_REG_SP, #-8]
    cmp x9, #3
    cset w11, eq
Larith_finish_is_undefined:
    ARITH_BOOL_FINISH 1
Larith_is_null:
    ldur x9, [JS_ASM_REG_SP, #-8]
    cmp x9, #2
    cset w11, eq
Larith_finish_is_null:
    ARITH_BOOL_FINISH 1
Larith_typeof_is_undefined:
    ldur x9, [JS_ASM_REG_SP, #-8]
    cmn x9, #1
    b.ne Larith_primitive_typeof_is_undefined
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_CONTEXT
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    CALL_C js_asm_typeof_object
    cmp w0, #JS_ATOM_undefined
    cset w11, eq
    b Larith_finish_typeof_is_undefined
Larith_primitive_typeof_is_undefined:
    cmp x9, #3
    cset w11, eq
Larith_finish_typeof_is_undefined:
    ARITH_BOOL_FINISH 1
Larith_typeof_is_function:
    ldur x9, [JS_ASM_REG_SP, #-8]
    cmn x9, #1
    b.ne Larith_primitive_typeof_is_function
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_CONTEXT
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    CALL_C js_asm_typeof_object
    cmp w0, #JS_ATOM_function
    cset w11, eq
    b Larith_finish_typeof_is_function
Larith_primitive_typeof_is_function:
    mov w11, #0
Larith_finish_typeof_is_function:
    ARITH_BOOL_FINISH 1
HIDDEN js_asm_typeof_object
HIDDEN js_asm_typeof_string
Larith_typeof:
    ldur x9, [JS_ASM_REG_SP, #-8]
    cbz x9, Larith_typeof_number
    cmp x9, #8
    b.eq Larith_typeof_number
    cmp x9, #3
    b.eq Larith_typeof_undefined
    cmp x9, #1
    b.eq Larith_typeof_boolean
    cmp x9, #2
    b.eq Larith_typeof_object_atom
    cmp x9, #7
    b.eq Larith_typeof_bigint
    cmn x9, #-JS_ASM_TAG_BIG_INT
    b.eq Larith_typeof_bigint
    cmn x9, #-JS_ASM_TAG_SYMBOL
    b.eq Larith_typeof_symbol
    cmn x9, #-JS_ASM_TAG_STRING
    b.eq Larith_typeof_string_atom
    cmn x9, #-JS_ASM_TAG_STRING_ROPE
    b.eq Larith_typeof_string_atom
    cmn x9, #1
    b.eq Larith_typeof_object_class
    mov w3, #JS_ATOM_unknown
    b Larith_typeof_replace
Larith_typeof_number:
    mov w3, #JS_ATOM_number
    b Larith_typeof_replace
Larith_typeof_undefined:
    mov w3, #JS_ATOM_undefined
    b Larith_typeof_replace
Larith_typeof_boolean:
    mov w3, #JS_ATOM_boolean
    b Larith_typeof_replace
Larith_typeof_object_atom:
    mov w3, #JS_ATOM_object
    b Larith_typeof_replace
Larith_typeof_bigint:
    mov w3, #JS_ATOM_bigint
    b Larith_typeof_replace
Larith_typeof_symbol:
    mov w3, #JS_ATOM_symbol
    b Larith_typeof_replace
Larith_typeof_string_atom:
    mov w3, #JS_ATOM_string
    b Larith_typeof_replace
Larith_typeof_object_class:
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_CONTEXT
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    CALL_C js_asm_typeof_object
    mov w3, w0
Larith_typeof_replace:
    /* Save the selected atom across reference release and possible finalizers. */
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    tbz x2, #63, Larith_typeof_make_string
    str x3, [sp, #-16]!
    RELEASE_VALUE
    ldr x3, [sp], #16
Larith_typeof_make_string:
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_CONTEXT
    mov w1, w3
    CALL_C js_asm_typeof_string
    stp x0, x1, [JS_ASM_REG_SP, #-16]
    NEXT
.purgem ARITH_SLOW
.purgem ARITH_BOOL_FINISH
.purgem REFERENCE_EQUAL

/* Local indexes are decoded and the PC committed solely in assembly.
 * w1 survives each fast-path test and supplies the fixed semantic fallback.
 */
.macro ARITH_LOCAL_ENTER
    /* Two temporary JSValues and a stable local-slot address. */
    sub sp, sp, #48
    str x15, [sp, #32]
    ldp x1, x2, [x15]
    stp x1, x2, [sp]
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
.endm
.macro ARITH_LOCAL_DUP
    ldp x1, x2, [sp]
    tbz x2, #63, Llocal_dup_done\@
    ldur w9, [x1, #-4]
    add w9, w9, #1
    stur w9, [x1, #-4]
Llocal_dup_done\@:
.endm
.macro ARITH_LOCAL_COMMIT
    /* set_value ordering: publish result before releasing the current local.
     * Coercion may have reassigned it, so reload instead of freeing the copy. */
    ldr x15, [sp, #32]
    ldp x1, x2, [x15]
    ldp x3, x4, [sp]
    stp x3, x4, [x15]
    RELEASE_VALUE
Llocal_commit_done\@:
.endm
.macro ARITH_LOCAL_LEAVE name
Larith_local_done_\name:
    .cfi_remember_state
    add sp, sp, #48
    NEXT
Larith_local_error_\name:
    .cfi_restore_state
    add sp, sp, #48
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_raise_exception
    ldr JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_SP]
    b Laction
.endm
Larith_add_loc:
    ldrb w1, [JS_ASM_REG_PC], #1
    add x15, JS_ASM_REG_LOCALS, w1, uxtw #4
    ldp x11, x9, [x15]
    ldp x12, x10, [JS_ASM_REG_SP, #-16]
    orr x13, x9, x10
    cbnz x13, Larith_add_loc_float
    adds w13, w11, w12
    b.vs Larith_add_loc_overflow
    stp x13, xzr, [x15]
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT
Larith_add_loc_overflow:
    scvtf d0, w11
    scvtf d1, w12
    b Larith_add_loc_float_result
Larith_add_loc_float:
    cmp x9, #8
    b.ne Larith_local_slow_add_loc
    cmp x10, #8
    b.ne Larith_local_slow_add_loc
    fmov d0, x11
    fmov d1, x12
Larith_add_loc_float_result:
    fadd d0, d0, d1
    str d0, [x15]
    mov x9, #8
    str x9, [x15, #8]
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    NEXT
Larith_local_slow_add_loc:
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    ARITH_LOCAL_ENTER
    ldp x3, x4, [JS_ASM_REG_SP]
    stp x3, x4, [sp, #16]
    cmn x2, #-JS_ASM_TAG_STRING
    b.ne Larith_local_add_coerce
    cmn x4, #-JS_ASM_TAG_STRING
    b.ne Larith_local_add_coerce
    /* Test in-place concatenation before duplicating the local string. */
    mov x0, JS_ASM_REG_STATE
    ldp x2, x3, [sp, #16]
    CALL_C js_asm_local_concat_in_place
    cbz w0, Larith_local_add_concat
    ldp x1, x2, [sp, #16]
    RELEASE_VALUE
    b Larith_local_done_add_loc
Larith_local_add_concat:
    ARITH_LOCAL_DUP
    ldp x3, x4, [sp, #16]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_local_concat
    cmp x1, #6
    b.eq Larith_local_error_add_loc
    stp x0, x1, [sp]
    b Larith_local_add_commit
Larith_local_add_coerce:
    ARITH_LOCAL_DUP
    mov x0, JS_ASM_REG_STATE
    add x1, sp, #32
    CALL_C js_asm_local_add_cells
    cbnz w0, Larith_local_error_add_loc
Larith_local_add_commit:
    ARITH_LOCAL_COMMIT
    ARITH_LOCAL_LEAVE add_loc

.macro ARITH_LOCAL_UPDATE name, instruction
Larith_\name:
    ldrb w1, [JS_ASM_REG_PC], #1
    add x15, JS_ASM_REG_LOCALS, w1, uxtw #4
    ldp x11, x9, [x15]
    cbnz x9, Larith_local_slow_\name
    \instruction w11, w11, #1
    b.vs Larith_local_slow_\name
    str x11, [x15]
    NEXT
Larith_local_slow_\name:
    ARITH_LOCAL_ENTER
    ARITH_LOCAL_DUP
    mov x0, JS_ASM_REG_STATE
    add x1, sp, #16
    CALL_C js_asm_local_cells_\name
    cbnz w0, Larith_local_error_\name
    ARITH_LOCAL_COMMIT
    ARITH_LOCAL_LEAVE \name
.endm
    ARITH_LOCAL_UPDATE inc_loc, adds
    ARITH_LOCAL_UPDATE dec_loc, subs
.purgem ARITH_LOCAL_UPDATE
.purgem ARITH_LOCAL_ENTER
.purgem ARITH_LOCAL_DUP
.purgem ARITH_LOCAL_COMMIT
.purgem ARITH_LOCAL_LEAVE
