/* AArch64 arithmetic and comparison handlers. MIT license.
 * Included inside js_asm_run. NEXT must expand a private dispatch tail.
 * Calls only fixed semantic helpers, never an opcode interpreter.
 */
.macro ARITH_SLOW name, delta=0
Larith_slow_\name:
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
LLVM_plain_neq
LLVM_plain_strict_eq
LLVM_plain_strict_neq
LLVM_plain_is_undefined_or_null

LLVM_plain_is_undefined

LLVM_plain_is_null

LLVM_plain_typeof_is_undefined

LLVM_plain_typeof_is_function

HIDDEN js_asm_typeof_object
HIDDEN js_asm_typeof_string
LLVM_plain_typeof

.purgem ARITH_SLOW

/* Shared typed local arithmetic: numeric fast paths and coercion protocols. */
LLVM_plain_add_loc
LLVM_plain_inc_loc
LLVM_plain_dec_loc
