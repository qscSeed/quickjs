/* Common noninteger ToBoolean paths, without a C call or borrowed RC pair.
 * Appended after the old exit so every earlier handler keeps its position.
 * Inputs remain unchanged until the caller consumes its owned operand. */
.macro TRUTHY_INLINE payload, tag, result, miss
    cmp \tag, #8
    b.eq Ltruthy_float\@
    cmn \tag, #1
    b.eq Ltruthy_object\@
    cmn \tag, #-JS_ASM_TAG_STRING
    b.eq Ltruthy_string\@
    cmn \tag, #-JS_ASM_TAG_STRING_ROPE
    b.eq Ltruthy_string\@
    cmp \tag, #7
    b.eq Ltruthy_short_bigint\@
    cmn \tag, #-JS_ASM_TAG_SYMBOL
    b.ne \miss
    mov \result, #1
    b Ltruthy_done\@
Ltruthy_float\@:
    fmov d0, \payload
    fcmp d0, #0.0
    cset \result, ne
    csel \result, wzr, \result, vs
    b Ltruthy_done\@
Ltruthy_object\@:
    ldrb \result, [\payload, #JS_ASM_OBJECT_HTMLDDA]
    and \result, \result, #1
    eor \result, \result, #1
    b Ltruthy_done\@
Ltruthy_string\@:
    ldr \result, [\payload]
    and \result, \result, #0x7fffffff
    cmp \result, #0
    cset \result, ne
    b Ltruthy_done\@
Ltruthy_short_bigint\@:
    cmp \payload, #0
    cset \result, ne
Ltruthy_done\@:
.endm

.macro TRUTHY_BRANCH name
Ltruthy_branch_\name:
    TRUTHY_INLINE x10, x11, w12, Lbranch_truth_slow_\name
    mov w10, w12
    ldp x1, x2, [JS_ASM_REG_SP, #-16]!
    RELEASE_VALUE 1
    b Lbranch_truth_ready_\name
.endm
TRUTHY_BRANCH if_true
TRUTHY_BRANCH if_false
TRUTHY_BRANCH if_true8
TRUTHY_BRANCH if_false8
.purgem TRUTHY_BRANCH

Ltruthy_lnot:
    ldp x10, x11, [JS_ASM_REG_SP, #-16]
    TRUTHY_INLINE x10, x11, w12, Larith_slow_lnot
    eor w11, w12, #1
    ldp x1, x2, [JS_ASM_REG_SP, #-16]
    RELEASE_VALUE 1
    mov x9, #1
    stp x11, x9, [JS_ASM_REG_SP, #-16]
    NEXT

#ifdef JS_ASM_TOS_CACHE
.macro TRUTHY_CACHED_BRANCH name, width, invert
Ltruthy_cached_\name:
    TRUTHY_INLINE x0, x1, w10, Lcache_miss_\name
    mov x2, x1
    mov x1, x0
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    RELEASE_VALUE 1
    .if \width == 1
    ldrsb x9, [JS_ASM_REG_PC]
    .else
    ldrsw x9, [JS_ASM_REG_PC]
    .endif
    .if \invert
    cbnz w10, Ltruthy_cached_not_taken\@
    .else
    cbz w10, Ltruthy_cached_not_taken\@
    .endif
    add JS_ASM_REG_PC, JS_ASM_REG_PC, x9
    b Ltruthy_cached_branch_done\@
Ltruthy_cached_not_taken\@:
    add JS_ASM_REG_PC, JS_ASM_REG_PC, #\width
Ltruthy_cached_branch_done\@:
    POLL_NEXT
.endm
TRUTHY_CACHED_BRANCH if_true, 4, 0
TRUTHY_CACHED_BRANCH if_false, 4, 1
TRUTHY_CACHED_BRANCH if_true8, 1, 0
TRUTHY_CACHED_BRANCH if_false8, 1, 1
.purgem TRUTHY_CACHED_BRANCH

/* Unary logical-not keeps the operand/result in registers. Reference inputs
 * are materialized before a possible destructor observes the current frame. */
Lcache_lnot:
    cmp x1, #3
    b.hi Lcache_lnot_complex
    cmp w0, #0
    cset w0, eq
    mov x1, #1
    NEXT_CACHED
Lcache_lnot_complex:
    TRUTHY_INLINE x0, x1, w10, Lcache_spill_lnot
    eor w10, w10, #1
    tbz x1, #63, Lcache_lnot_result
    stp x0, x1, [JS_ASM_REG_SP, #-16]
    mov x2, x1
    mov x1, x0
    RELEASE_VALUE 1
Lcache_lnot_result:
    mov w0, w10
    mov x1, #1
    NEXT_CACHED
#endif
.purgem TRUTHY_INLINE
