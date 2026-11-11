/* AArch64 arithmetic and comparison handlers. MIT license.
 * Included inside js_asm_run. NEXT must expand a private dispatch tail.
 * Calls only fixed semantic helpers, never an opcode interpreter.
 */
.macro ARITH_SLOW name
Larith_slow_\name:
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_arith_\name
    b C_SYMBOL(qjs_bc_resume_native_arith_result_\name)
.endm

LLVM_plain_add
    ARITH_SLOW add
LLVM_plain_sub
    ARITH_SLOW sub
LLVM_plain_mul
    ARITH_SLOW mul
LLVM_plain_div
    ARITH_SLOW div
LLVM_plain_mod
    ARITH_SLOW mod
LLVM_plain_pow
    ARITH_SLOW pow
LLVM_plain_shl
    ARITH_SLOW shl
LLVM_plain_sar
    ARITH_SLOW sar
LLVM_plain_shr
    ARITH_SLOW shr
LLVM_plain_and
    ARITH_SLOW and
LLVM_plain_or
    ARITH_SLOW or
LLVM_plain_xor
    ARITH_SLOW xor
LLVM_plain_neg
    ARITH_SLOW neg
LLVM_plain_not
    ARITH_SLOW not
LLVM_plain_inc
    ARITH_SLOW inc
LLVM_plain_dec
    ARITH_SLOW dec
LLVM_plain_post_inc
    ARITH_SLOW post_inc

LLVM_plain_post_dec
    ARITH_SLOW post_dec

LLVM_plain_plus
    ARITH_SLOW plus
LLVM_plain_lnot

LLVM_plain_lt
    ARITH_SLOW lt
LLVM_plain_lte
    ARITH_SLOW lte
LLVM_plain_gt
    ARITH_SLOW gt
LLVM_plain_gte
    ARITH_SLOW gte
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
