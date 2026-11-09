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
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x19
    CALL_C js_asm_arith_\name
    ldr x21, [x19, #JS_ASM_SP]
    cbnz w0, Laction
    .if \delta < 0
    sub x21, x21, #(-\delta)
    .elseif \delta > 0
    add x21, x21, #\delta
    .endif
    NEXT
.endm

/* Preserve the boolean across finalizers, release exactly the owned operands. */
.macro ARITH_BOOL_FINISH count
    .if \count == 2
    ldp x1, x2, [x21, #-32]
    RELEASE_VALUE 1
Larith_bool_second\@:
    .endif
    ldp x1, x2, [x21, #-16]
    RELEASE_VALUE 1
Larith_bool_store\@:
    mov x9, #1
    .if \count == 2
    stp x11, x9, [x21, #-32]
    sub x21, x21, #16
    .else
    stp x11, x9, [x21, #-16]
    .endif
    NEXT
.endm

/* Original object/null/undefined equality cases; other tags retain coercion. */
.macro REFERENCE_EQUAL invert=0, strict=0
    ldp x3, x4, [x21, #-32]
    ldp x5, x6, [x21, #-16]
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

/* Read two integers without modifying the operand stack on a miss. */
.macro ARITH_INTS name
    ldur x9, [x21, #-24]
    ldur x10, [x21, #-8]
    orr x9, x9, x10
    cbnz x9, Larith_slow_\name
    ldur w11, [x21, #-32]
    ldur w12, [x21, #-16]
.endm
.macro ARITH_INT_RESULT
#ifdef JS_ASM_TOS_CACHE
    mov w0, w11
    mov x1, #0
    sub x21, x21, #16
    NEXT_CACHED
#else
    stur x11, [x21, #-32]
    stur xzr, [x21, #-24]
    sub x21, x21, #16
    NEXT
#endif
.endm
/* Numeric mixed INT/FLOAT64 operands. No coercion or reference changes. */
.macro ARITH_NUMBERS name
    ldur x9, [x21, #-24]
    cbz x9, Lnum_int1\@
    cmp x9, #8
    b.ne Larith_slow_\name
    ldur d0, [x21, #-32]
    b Lnum_second\@
Lnum_int1\@:
    ldur w11, [x21, #-32]
    scvtf d0, w11
Lnum_second\@:
    ldur x9, [x21, #-8]
    cbz x9, Lnum_int2\@
    cmp x9, #8
    b.ne Larith_slow_\name
    ldur d1, [x21, #-16]
    b Lnum_done\@
Lnum_int2\@:
    ldur w12, [x21, #-16]
    scvtf d1, w12
Lnum_done\@:
.endm
Larith_add:
    ldur x9, [x21, #-24]
    ldur x10, [x21, #-8]
    orr x9, x9, x10
    cbnz x9, Larith_fp_add
    ldur w11, [x21, #-32]
    ldur w12, [x21, #-16]
    adds w11, w11, w12
    b.vs Larith_fp_add
    ARITH_INT_RESULT
Larith_fp_add:
    ARITH_NUMBERS add
    fadd d0, d0, d1
    stur d0, [x21, #-32]
    mov x9, #8
    stur x9, [x21, #-24]
    sub x21, x21, #16
    NEXT
    ARITH_SLOW add, -16
Larith_sub:
    ldur x9, [x21, #-24]
    ldur x10, [x21, #-8]
    orr x9, x9, x10
    cbnz x9, Larith_fp_sub
    ldur w11, [x21, #-32]
    ldur w12, [x21, #-16]
    subs w11, w11, w12
    b.vs Larith_fp_sub
    ARITH_INT_RESULT
Larith_fp_sub:
    ARITH_NUMBERS sub
    fsub d0, d0, d1
    stur d0, [x21, #-32]
    mov x9, #8
    stur x9, [x21, #-24]
    sub x21, x21, #16
    NEXT
    ARITH_SLOW sub, -16
Larith_mul:
    ldur x9, [x21, #-24]
    ldur x10, [x21, #-8]
    orr x9, x9, x10
    cbnz x9, Larith_fp_mul
    ldur w11, [x21, #-32]
    ldur w12, [x21, #-16]
    smull x13, w11, w12
    cmp x13, w13, sxtw
    b.ne Larith_fp_mul
    cbnz w13, Larith_mul_nonzero
    orr w14, w11, w12
    tbnz w14, #31, Larith_fp_mul
Larith_mul_nonzero:
    mov w11, w13
    ARITH_INT_RESULT
Larith_fp_mul:
    ARITH_NUMBERS mul
    fmul d0, d0, d1
    stur d0, [x21, #-32]
    mov x9, #8
    stur x9, [x21, #-24]
    sub x21, x21, #16
    NEXT
    ARITH_SLOW mul, -16
/* Numbers never require coercion or ownership changes. Integer division
 * keeps JS_NewFloat64's integer/negative-zero representation; mixed/float
 * division keeps the slow arithmetic helper's FLOAT64 representation. */
Larith_div:
    ldur x9, [x21, #-24]
    ldur x10, [x21, #-8]
    orr x9, x9, x10
    cbnz x9, Larith_div_numbers
    ldur w11, [x21, #-32]
    ldur w12, [x21, #-16]
    cbz w12, Larith_div_int_fp
    mov w13, #0x80000000
    cmp w11, w13
    b.ne Larith_div_zero_check
    cmn w12, #1
    b.eq Larith_div_int_fp
Larith_div_zero_check:
    cbnz w11, Larith_div_nonzero
    tbnz w12, #31, Larith_div_int_fp
Larith_div_nonzero:
    sdiv w13, w11, w12
    msub w14, w13, w12, w11
    cbnz w14, Larith_div_int_fp
    mov w11, w13
    ARITH_INT_RESULT
Larith_div_int_fp:
    scvtf d0, w11
    scvtf d1, w12
    b Larith_div_compute
Larith_div_numbers:
    ARITH_NUMBERS div
Larith_div_compute:
    fdiv d0, d0, d1
#ifdef JS_ASM_TOS_CACHE
    fmov x0, d0
    mov x1, #8
    sub x21, x21, #16
    NEXT_CACHED
#else
    stur d0, [x21, #-32]
    mov x9, #8
    stur x9, [x21, #-24]
    sub x21, x21, #16
    NEXT
#endif
    ARITH_SLOW div, -16
Larith_mod:
    ARITH_INTS mod
    tbnz w11, #31, Larith_slow_mod
    cmp w12, #0
    b.le Larith_slow_mod
    sdiv w13, w11, w12
    msub w11, w13, w12, w11
    ARITH_INT_RESULT
    ARITH_SLOW mod, -16
Larith_pow:
    ARITH_INTS pow
    cbnz w12, Larith_slow_pow
    mov w11, #1
    ARITH_INT_RESULT
    ARITH_SLOW pow, -16
Larith_shl:
    ARITH_INTS shl
    lslv w11, w11, w12
    ARITH_INT_RESULT
    ARITH_SLOW shl, -16
Larith_sar:
    ARITH_INTS sar
    asrv w11, w11, w12
    ARITH_INT_RESULT
    ARITH_SLOW sar, -16
Larith_shr:
    ARITH_INTS shr
    lsrv w11, w11, w12
    tbz w11, #31, Larith_shr_int
    ucvtf d0, w11
    stur d0, [x21, #-32]
    mov x9, #8
    stur x9, [x21, #-24]
    sub x21, x21, #16
    NEXT
Larith_shr_int:
    ARITH_INT_RESULT
    ARITH_SLOW shr, -16
Larith_and:
    ARITH_INTS and
    and w11, w11, w12
    ARITH_INT_RESULT
    ARITH_SLOW and, -16
Larith_or:
    ARITH_INTS or
    orr w11, w11, w12
    ARITH_INT_RESULT
    ARITH_SLOW or, -16
Larith_xor:
    ARITH_INTS xor
    eor w11, w11, w12
    ARITH_INT_RESULT
    ARITH_SLOW xor, -16
Larith_neg:
    ldur x9, [x21, #-8]
    cmp x9, #8
    b.eq Larith_neg_float
    cmp x9, #2
    b.hi Larith_slow_neg
    ldur w11, [x21, #-16]
    cbz w11, Larith_neg_zero
    negs w11, w11
    b.vs Larith_neg_overflow
#ifdef JS_ASM_TOS_CACHE
    mov w0, w11
    mov x1, #0
    NEXT_CACHED
#else
    stp x11, xzr, [x21, #-16]
    NEXT
#endif
Larith_neg_float:
    ldur d0, [x21, #-16]
    b Larith_neg_fp_flip
Larith_neg_overflow:
    // Wrapped INT32_MIN is unchanged; negating its exact double gives 2**31.
    scvtf d0, w11
Larith_neg_fp_flip:
    fneg d0, d0
    b Larith_neg_fp_result
Larith_neg_zero:
    mov x9, #0x8000000000000000
    fmov d0, x9
Larith_neg_fp_result:
#ifdef JS_ASM_TOS_CACHE
    fmov x0, d0
    mov x1, #8
    NEXT_CACHED
#else
    stur d0, [x21, #-16]
    mov x9, #8
    stur x9, [x21, #-8]
    NEXT
#endif
    ARITH_SLOW neg
Larith_not:
    ldur x9, [x21, #-8]
    cbnz x9, Larith_slow_not
    ldur w11, [x21, #-16]
    mvn w11, w11
    stur x11, [x21, #-16]
    NEXT
    ARITH_SLOW not
Larith_inc:
    ldur x9, [x21, #-8]
    cbnz x9, Larith_slow_inc
    ldur w11, [x21, #-16]
    adds w11, w11, #1
    b.vs Larith_slow_inc
    stur x11, [x21, #-16]
    NEXT
    ARITH_SLOW inc
Larith_dec:
    ldur x9, [x21, #-8]
    cbnz x9, Larith_slow_dec
    ldur w11, [x21, #-16]
    subs w11, w11, #1
    b.vs Larith_slow_dec
    stur x11, [x21, #-16]
    NEXT
    ARITH_SLOW dec
Larith_post_inc:
    ldur x9, [x21, #-8]
    cbnz x9, Larith_slow_post_inc
    ldur w11, [x21, #-16]
    adds w11, w11, #1
    b.vs Larith_slow_post_inc
    stp x11, xzr, [x21], #16
    NEXT
    ARITH_SLOW post_inc, 16
Larith_post_dec:
    ldur x9, [x21, #-8]
    cbnz x9, Larith_slow_post_dec
    ldur w11, [x21, #-16]
    subs w11, w11, #1
    b.vs Larith_slow_post_dec
    stp x11, xzr, [x21], #16
    NEXT
    ARITH_SLOW post_dec, 16
Larith_plus:
    ldur x9, [x21, #-8]
    cbz x9, Larith_plus_done
    cmp x9, #8
    b.eq Larith_plus_done
    cmp x9, #2
    b.hi Larith_slow_plus
    stur xzr, [x21, #-8]
Larith_plus_done:
    NEXT
    ARITH_SLOW plus
Larith_lnot:
    ldur x9, [x21, #-8]
    cmp x9, #3
    b.hi Ltruthy_lnot
    ldur w11, [x21, #-16]
    cmp w11, #0
    cset w11, eq
    stur x11, [x21, #-16]
    mov x9, #1
    stur x9, [x21, #-8]
    NEXT
Larith_slow_lnot:
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x28
    ldp x1, x2, [x21, #-16]
    CALL_C js_asm_truthy
    eor w11, w0, #1
    ARITH_BOOL_FINISH 1
Larith_lt:
    ldur x9, [x21, #-24]
    ldur x10, [x21, #-8]
    orr x9, x9, x10
    cbnz x9, Larith_cmp_fp_lt
    ldur w11, [x21, #-32]
    ldur w12, [x21, #-16]
    cmp w11, w12
    cset w11, lt
    b Larith_cmp_result_lt
Larith_cmp_fp_lt:
    ARITH_NUMBERS lt
    fcmp d0, d1
    cset w11, mi
Larith_cmp_result_lt:
    mov x9, #1
    stp x11, x9, [x21, #-32]
    sub x21, x21, #16
    NEXT
    ARITH_SLOW lt, -16
Larith_lte:
    ldur x9, [x21, #-24]
    ldur x10, [x21, #-8]
    orr x9, x9, x10
    cbnz x9, Larith_cmp_fp_lte
    ldur w11, [x21, #-32]
    ldur w12, [x21, #-16]
    cmp w11, w12
    cset w11, le
    b Larith_cmp_result_lte
Larith_cmp_fp_lte:
    ARITH_NUMBERS lte
    fcmp d0, d1
    cset w11, ls
Larith_cmp_result_lte:
    mov x9, #1
    stp x11, x9, [x21, #-32]
    sub x21, x21, #16
    NEXT
    ARITH_SLOW lte, -16
Larith_gt:
    ldur x9, [x21, #-24]
    ldur x10, [x21, #-8]
    orr x9, x9, x10
    cbnz x9, Larith_cmp_fp_gt
    ldur w11, [x21, #-32]
    ldur w12, [x21, #-16]
    cmp w11, w12
    cset w11, gt
    b Larith_cmp_result_gt
Larith_cmp_fp_gt:
    ARITH_NUMBERS gt
    fcmp d0, d1
    cset w11, gt
Larith_cmp_result_gt:
    mov x9, #1
    stp x11, x9, [x21, #-32]
    sub x21, x21, #16
    NEXT
    ARITH_SLOW gt, -16
Larith_gte:
    ldur x9, [x21, #-24]
    ldur x10, [x21, #-8]
    orr x9, x9, x10
    cbnz x9, Larith_cmp_fp_gte
    ldur w11, [x21, #-32]
    ldur w12, [x21, #-16]
    cmp w11, w12
    cset w11, ge
    b Larith_cmp_result_gte
Larith_cmp_fp_gte:
    ARITH_NUMBERS gte
    fcmp d0, d1
    cset w11, ge
Larith_cmp_result_gte:
    mov x9, #1
    stp x11, x9, [x21, #-32]
    sub x21, x21, #16
    NEXT
    ARITH_SLOW gte, -16
Larith_eq:
    ldur x9, [x21, #-24]
    ldur x10, [x21, #-8]
    orr x9, x9, x10
    cbnz x9, Larith_cmp_fp_eq
    ldur w11, [x21, #-32]
    ldur w12, [x21, #-16]
    cmp w11, w12
    cset w11, eq
    b Larith_cmp_result_eq
Larith_cmp_fp_eq:
    ARITH_NUMBERS eq
    fcmp d0, d1
    cset w11, eq
Larith_cmp_result_eq:
    mov x9, #1
    stp x11, x9, [x21, #-32]
    sub x21, x21, #16
    NEXT
    ARITH_SLOW eq, -16
Larith_neq:
    ldur x9, [x21, #-24]
    ldur x10, [x21, #-8]
    orr x9, x9, x10
    cbnz x9, Larith_cmp_fp_neq
    ldur w11, [x21, #-32]
    ldur w12, [x21, #-16]
    cmp w11, w12
    cset w11, ne
    b Larith_cmp_result_neq
Larith_cmp_fp_neq:
    ARITH_NUMBERS neq
    fcmp d0, d1
    cset w11, ne
Larith_cmp_result_neq:
    mov x9, #1
    stp x11, x9, [x21, #-32]
    sub x21, x21, #16
    NEXT
    ARITH_SLOW neq, -16
Larith_strict_eq:
    ldur x9, [x21, #-24]
    ldur x10, [x21, #-8]
    orr x9, x9, x10
    cbnz x9, Larith_cmp_fp_strict_eq
    ldur w11, [x21, #-32]
    ldur w12, [x21, #-16]
    cmp w11, w12
    cset w11, eq
    b Larith_cmp_result_strict_eq
Larith_cmp_fp_strict_eq:
    ARITH_NUMBERS strict_eq
    fcmp d0, d1
    cset w11, eq
Larith_cmp_result_strict_eq:
    mov x9, #1
    stp x11, x9, [x21, #-32]
    sub x21, x21, #16
    NEXT
Larith_slow_strict_eq:
    REFERENCE_EQUAL 0, 1
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x28
    ldp x1, x2, [x21, #-32]
    ldp x3, x4, [x21, #-16]
    CALL_C js_asm_strict_compare
    mov w11, w0
    ARITH_BOOL_FINISH 2
Larith_strict_neq:
    ldur x9, [x21, #-24]
    ldur x10, [x21, #-8]
    orr x9, x9, x10
    cbnz x9, Larith_cmp_fp_strict_neq
    ldur w11, [x21, #-32]
    ldur w12, [x21, #-16]
    cmp w11, w12
    cset w11, ne
    b Larith_cmp_result_strict_neq
Larith_cmp_fp_strict_neq:
    ARITH_NUMBERS strict_neq
    fcmp d0, d1
    cset w11, ne
Larith_cmp_result_strict_neq:
    mov x9, #1
    stp x11, x9, [x21, #-32]
    sub x21, x21, #16
    NEXT
Larith_slow_strict_neq:
    REFERENCE_EQUAL 1, 1
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x28
    ldp x1, x2, [x21, #-32]
    ldp x3, x4, [x21, #-16]
    CALL_C js_asm_strict_compare
    eor w11, w0, #1
    ARITH_BOOL_FINISH 2
Larith_is_undefined_or_null:
    ldur x9, [x21, #-8]
    sub x10, x9, #2
    cmp x10, #1
    cset w11, ls
Larith_finish_is_undefined_or_null:
    ARITH_BOOL_FINISH 1
Larith_is_undefined:
    ldur x9, [x21, #-8]
    cmp x9, #3
    cset w11, eq
Larith_finish_is_undefined:
    ARITH_BOOL_FINISH 1
Larith_is_null:
    ldur x9, [x21, #-8]
    cmp x9, #2
    cset w11, eq
Larith_finish_is_null:
    ARITH_BOOL_FINISH 1
Larith_typeof_is_undefined:
    ldur x9, [x21, #-8]
    cmn x9, #1
    b.ne Larith_primitive_typeof_is_undefined
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x28
    ldp x1, x2, [x21, #-16]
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
    ldur x9, [x21, #-8]
    cmn x9, #1
    b.ne Larith_primitive_typeof_is_function
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x28
    ldp x1, x2, [x21, #-16]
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
    ldur x9, [x21, #-8]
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
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x28
    ldp x1, x2, [x21, #-16]
    CALL_C js_asm_typeof_object
    mov w3, w0
Larith_typeof_replace:
    /* Save the selected atom across reference release and possible finalizers. */
    ldp x1, x2, [x21, #-16]
    tbz x2, #63, Larith_typeof_make_string
    str x3, [sp, #-16]!
    RELEASE_VALUE
    ldr x3, [sp], #16
Larith_typeof_make_string:
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x28
    mov w1, w3
    CALL_C js_asm_typeof_string
    stp x0, x1, [x21, #-16]
    NEXT
.purgem ARITH_SLOW
.purgem ARITH_INTS
.purgem ARITH_INT_RESULT
.purgem ARITH_NUMBERS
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
    stp x20, x21, [x19, #JS_ASM_PC]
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
    mov x0, x19
    CALL_C js_asm_raise_exception
    ldr x21, [x19, #JS_ASM_SP]
    b Laction
.endm
Larith_add_loc:
    ldrb w1, [x20], #1
    add x15, x25, w1, uxtw #4
    ldp x11, x9, [x15]
    ldp x12, x10, [x21, #-16]
    orr x13, x9, x10
    cbnz x13, Larith_add_loc_float
    adds w13, w11, w12
    b.vs Larith_add_loc_overflow
    stp x13, xzr, [x15]
    sub x21, x21, #16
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
    sub x21, x21, #16
    NEXT
Larith_local_slow_add_loc:
    sub x21, x21, #16
    ARITH_LOCAL_ENTER
    ldp x3, x4, [x21]
    stp x3, x4, [sp, #16]
    cmn x2, #-JS_ASM_TAG_STRING
    b.ne Larith_local_add_coerce
    cmn x4, #-JS_ASM_TAG_STRING
    b.ne Larith_local_add_coerce
    /* Test in-place concatenation before duplicating the local string. */
    mov x0, x19
    ldp x2, x3, [sp, #16]
    CALL_C js_asm_local_concat_in_place
    cbz w0, Larith_local_add_concat
    ldp x1, x2, [sp, #16]
    RELEASE_VALUE
    b Larith_local_done_add_loc
Larith_local_add_concat:
    ARITH_LOCAL_DUP
    ldp x3, x4, [sp, #16]
    mov x0, x19
    CALL_C js_asm_local_concat
    cmp x1, #6
    b.eq Larith_local_error_add_loc
    stp x0, x1, [sp]
    b Larith_local_add_commit
Larith_local_add_coerce:
    ARITH_LOCAL_DUP
    mov x0, x19
    add x1, sp, #32
    CALL_C js_asm_local_add_cells
    cbnz w0, Larith_local_error_add_loc
Larith_local_add_commit:
    ARITH_LOCAL_COMMIT
    ARITH_LOCAL_LEAVE add_loc

.macro ARITH_LOCAL_UPDATE name, instruction
Larith_\name:
    ldrb w1, [x20], #1
    add x15, x25, w1, uxtw #4
    ldp x11, x9, [x15]
    cbnz x9, Larith_local_slow_\name
    \instruction w11, w11, #1
    b.vs Larith_local_slow_\name
    str x11, [x15]
    NEXT
Larith_local_slow_\name:
    ARITH_LOCAL_ENTER
    ARITH_LOCAL_DUP
    mov x0, x19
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
