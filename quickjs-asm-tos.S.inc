/* Experimental one-value cache. x0/x1 own [SP-16]; x24 is its dispatch table.
 * Every unsupported consumer spills before entering its ordinary handler.
 * Numeric misses likewise materialize the unmodified input before fallback.
 */
Lcache_flush:
    stp x0, x1, [x21, #-16]
    ldr x9, [x22, w23, uxtw #3]
    br x9

.macro CACHE_SPILL_ENTRY name
Lcache_spill_\name:
    stp x0, x1, [x21, #-16]
    b handler_\name
.endm
#define DEF(id, size, pop, push, f) CACHE_SPILL_ENTRY id
#define def(id, size, pop, push, f)
#include "quickjs-opcode.h"

/* A fixed miss target avoids an additional polymorphic indirect dispatch. */
.macro CACHE_MISS name
Lcache_miss_\name:
    stp x0, x1, [x21, #-16]
    b handler_\name
.endm
.macro CACHE_NUMBER name
    cmp x1, #8
    b.eq Lcache_top_fp\@
    cbnz x1, Lcache_miss_\name
    scvtf d1, w0
    b Lcache_lower\@
Lcache_top_fp\@:
    fmov d1, x0
Lcache_lower\@:
    cbz x9, Lcache_lower_int\@
    cmp x9, #8
    b.ne Lcache_miss_\name
    ldur d0, [x21, #-32]
    b Lcache_numbers_done\@
Lcache_lower_int\@:
    ldur w11, [x21, #-32]
    scvtf d0, w11
Lcache_numbers_done\@:
.endm
.macro CACHE_ARITH name
Lcache_\name:
    ldur x9, [x21, #-24]
    orr x10, x9, x1
    cbnz x10, Lcache_numeric_\name
    ldur w11, [x21, #-32]
    .ifc \name,add
    adds w12, w11, w0
    b.vs Lcache_numeric_\name
    .else
    .ifc \name,sub
    subs w12, w11, w0
    b.vs Lcache_numeric_\name
    .else
    smull x12, w11, w0
    cmp x12, w12, sxtw
    b.ne Lcache_numeric_\name
    cbnz x12, Lcache_mul_ok\@
    orr w13, w11, w0
    tbnz w13, #31, Lcache_numeric_\name
Lcache_mul_ok\@:
    .endif
    .endif
    mov w0, w12
    sub x21, x21, #16
    NEXT_CACHED
Lcache_numeric_\name:
    CACHE_NUMBER \name
    .ifc \name,add
    fadd d0, d0, d1
    .else
    .ifc \name,sub
    fsub d0, d0, d1
    .else
    fmul d0, d0, d1
    .endif
    .endif
    fmov x0, d0
    mov x1, #8
    sub x21, x21, #16
    NEXT_CACHED
    CACHE_MISS \name
.endm
CACHE_ARITH add
CACHE_ARITH sub
CACHE_ARITH mul

.macro CACHE_BIT name, instruction
Lcache_\name:
    cbnz x1, Lcache_miss_\name
    ldur x9, [x21, #-24]
    cbnz x9, Lcache_miss_\name
    ldur w11, [x21, #-32]
    \instruction w12, w11, w0
    .ifc \name,shr
    tbnz w12, #31, Lcache_miss_\name
    .endif
    mov w0, w12
    sub x21, x21, #16
    NEXT_CACHED
    CACHE_MISS \name
.endm
CACHE_BIT and, and
CACHE_BIT or, orr
CACHE_BIT xor, eor
CACHE_BIT shl, lsl
CACHE_BIT sar, asr
CACHE_BIT shr, lsr

.macro CACHE_COMPARE name, condition, fp_condition
Lcache_\name:
    ldur x9, [x21, #-24]
    orr x10, x9, x1
    cbnz x10, Lcache_cmp_numeric\@
    ldur w11, [x21, #-32]
    cmp w11, w0
    cset w0, \condition
    b Lcache_cmp_done\@
Lcache_cmp_numeric\@:
    CACHE_NUMBER \name
    fcmp d0, d1
    cset w0, \fp_condition
Lcache_cmp_done\@:
    mov x1, #1
    sub x21, x21, #16
    NEXT_CACHED
    CACHE_MISS \name
.endm
CACHE_COMPARE lt, lt, mi
CACHE_COMPARE lte, le, ls
CACHE_COMPARE gt, gt, gt
CACHE_COMPARE gte, ge, ge
CACHE_COMPARE eq, eq, eq
CACHE_COMPARE neq, ne, ne
CACHE_COMPARE strict_eq, eq, eq
CACHE_COMPARE strict_neq, ne, ne

.macro CACHE_BRANCH name, width, invert
Lcache_\name:
    cmp x1, #3
    b.hi Lcache_miss_\name
    .if \width == 1
    ldrsb x9, [x20]
    .else
    ldrsw x9, [x20]
    .endif
    .if \invert
    cbnz w0, Lcache_not_taken\@
    .else
    cbz w0, Lcache_not_taken\@
    .endif
    add x20, x20, x9
    b Lcache_branch_done\@
Lcache_not_taken\@:
    add x20, x20, #\width
Lcache_branch_done\@:
    sub x21, x21, #16
    POLL_NEXT
    CACHE_MISS \name
.endm
CACHE_BRANCH if_true, 4, 0
CACHE_BRANCH if_false, 4, 1
CACHE_BRANCH if_true8, 1, 0
CACHE_BRANCH if_false8, 1, 1

.macro CACHE_PUT name, base, width=2, index=-1
Lcache_\name:
    .if \index < 0
    .if \width == 1
    ldrb w9, [x20], #1
    .else
    ldrh w9, [x20], #2
    .endif
    add x10, \base, x9, lsl #4
    .else
    add x10, \base, #(\index * 16)
    .endif
    ldp x5, x6, [x10]
    stp x0, x1, [x10]
    tbz x6, #63, Lcache_put_done\@
    ldur w9, [x5, #-4]
    subs w9, w9, #1
    stur w9, [x5, #-4]
    b.gt Lcache_put_done\@
    // Materialize the transferred operand before a possible C finalizer.
    stp x0, x1, [x21, #-16]
    mov x1, x5
    mov x2, x6
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x19
    CALL_C js_asm_destroy_value
Lcache_put_done\@:
    sub x21, x21, #16
    NEXT
.endm
CACHE_PUT put_loc, x25
CACHE_PUT put_loc8, x25, 1
CACHE_PUT put_loc0, x25, 2, 0
CACHE_PUT put_loc1, x25, 2, 1
CACHE_PUT put_loc2, x25, 2, 2
CACHE_PUT put_loc3, x25, 2, 3
CACHE_PUT put_arg, x26
CACHE_PUT put_arg0, x26, 2, 0
CACHE_PUT put_arg1, x26, 2, 1
CACHE_PUT put_arg2, x26, 2, 2
CACHE_PUT put_arg3, x26, 2, 3

/* One slot per byte value. Only listed consumers accept a register-owned top. */
.macro CACHE_TABLE_ENTRY name
    .if OP_\name == OP_add
    .quad Lcache_add
    .elseif OP_\name == OP_sub
    .quad Lcache_sub
    .elseif OP_\name == OP_mul
    .quad Lcache_mul
    .elseif OP_\name == OP_and
    .quad Lcache_and
    .elseif OP_\name == OP_or
    .quad Lcache_or
    .elseif OP_\name == OP_xor
    .quad Lcache_xor
    .elseif OP_\name == OP_shl
    .quad Lcache_shl
    .elseif OP_\name == OP_sar
    .quad Lcache_sar
    .elseif OP_\name == OP_shr
    .quad Lcache_shr
    .elseif OP_\name == OP_lt
    .quad Lcache_lt
    .elseif OP_\name == OP_lte
    .quad Lcache_lte
    .elseif OP_\name == OP_gt
    .quad Lcache_gt
    .elseif OP_\name == OP_gte
    .quad Lcache_gte
    .elseif OP_\name == OP_eq
    .quad Lcache_eq
    .elseif OP_\name == OP_neq
    .quad Lcache_neq
    .elseif OP_\name == OP_strict_eq
    .quad Lcache_strict_eq
    .elseif OP_\name == OP_strict_neq
    .quad Lcache_strict_neq
    .elseif OP_\name == OP_if_true
    .quad Lcache_if_true
    .elseif OP_\name == OP_if_false
    .quad Lcache_if_false
    .elseif OP_\name == OP_if_true8
    .quad Lcache_if_true8
    .elseif OP_\name == OP_if_false8
    .quad Lcache_if_false8
    .elseif OP_\name == OP_put_loc
    .quad Lcache_put_loc
    .elseif OP_\name == OP_put_loc8
    .quad Lcache_put_loc8
    .elseif OP_\name == OP_put_loc0
    .quad Lcache_put_loc0
    .elseif OP_\name == OP_put_loc1
    .quad Lcache_put_loc1
    .elseif OP_\name == OP_put_loc2
    .quad Lcache_put_loc2
    .elseif OP_\name == OP_put_loc3
    .quad Lcache_put_loc3
    .elseif OP_\name == OP_put_arg
    .quad Lcache_put_arg
    .elseif OP_\name == OP_put_arg0
    .quad Lcache_put_arg0
    .elseif OP_\name == OP_put_arg1
    .quad Lcache_put_arg1
    .elseif OP_\name == OP_put_arg2
    .quad Lcache_put_arg2
    .elseif OP_\name == OP_put_arg3
    .quad Lcache_put_arg3
    .else
    .quad Lcache_spill_\name
    .endif
.endm
