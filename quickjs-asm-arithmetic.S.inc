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
LLVM_plain_post_inc
    ARITH_SLOW post_inc, 16

LLVM_plain_post_dec
    ARITH_SLOW post_dec, 16

LLVM_plain_plus
    ARITH_SLOW plus
LLVM_plain_lnot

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
LLVM_plain_is_undefined_or_null

LLVM_plain_is_undefined

LLVM_plain_is_null

LLVM_plain_typeof_is_undefined

LLVM_plain_typeof_is_function

HIDDEN js_asm_typeof_object
HIDDEN js_asm_typeof_string
LLVM_plain_typeof

.purgem ARITH_SLOW
.purgem ARITH_BOOL_FINISH
.purgem REFERENCE_EQUAL

/* Shared typed local arithmetic: numeric fast paths and coercion protocols. */
LLVM_plain_add_loc
LLVM_plain_inc_loc
LLVM_plain_dec_loc
