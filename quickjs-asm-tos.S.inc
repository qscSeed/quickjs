/* Experimental one-value cache. x0/x1 own [SP-16]; x23 is its dispatch table.
 * Every unsupported consumer spills before entering its ordinary handler.
 * Numeric misses likewise materialize the unmodified input before fallback.
 */
Lcache_flush:
    stp x0, x1, [x21, #-16]
    b Lcontrol_invalid
    nop // retain the original three-word cold entry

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

/* Numeric division consumes the cached divisor. Coercion/BigInt misses
 * leave both original operands available to the existing slow path. */
Lcache_div:
    ldur x9, [x21, #-24]
    orr x10, x9, x1
    cbnz x10, Lcache_div_numbers
    ldur w11, [x21, #-32]
    mov w12, w0
    cbz w12, Lcache_div_int_fp
    mov w13, #0x80000000
    cmp w11, w13
    b.ne Lcache_div_zero_check
    cmn w12, #1
    b.eq Lcache_div_int_fp
Lcache_div_zero_check:
    cbnz w11, Lcache_div_nonzero
    tbnz w12, #31, Lcache_div_int_fp
Lcache_div_nonzero:
    sdiv w13, w11, w12
    msub w14, w13, w12, w11
    cbnz w14, Lcache_div_int_fp
    mov w0, w13
    mov x1, #0
    sub x21, x21, #16
    NEXT_CACHED
Lcache_div_int_fp:
    scvtf d0, w11
    scvtf d1, w12
    b Lcache_div_compute
Lcache_div_numbers:
    CACHE_NUMBER div
Lcache_div_compute:
    fdiv d0, d0, d1
    fmov x0, d0
    mov x1, #8
    sub x21, x21, #16
    NEXT_CACHED
    CACHE_MISS div

Lcache_neg:
    cmp x1, #8
    b.eq Lcache_neg_float
    cmp x1, #2
    b.hi Lcache_miss_neg
    cbz w0, Lcache_neg_zero
    negs w0, w0
    b.vs Lcache_neg_overflow
    mov x1, #0
    NEXT_CACHED
Lcache_neg_float:
    fmov d0, x0
    b Lcache_neg_fp_flip
Lcache_neg_overflow:
    scvtf d0, w0
Lcache_neg_fp_flip:
    fneg d0, d0
    fmov x0, d0
    mov x1, #8
    NEXT_CACHED
Lcache_neg_zero:
    mov x0, #0x8000000000000000
    mov x1, #8
    NEXT_CACHED
    CACHE_MISS neg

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
    b.hi Ltruthy_cached_\name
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

/* Consume an owned register top directly. x4/x5 retain its receiver through
 * ordinary/prototype lookup; all C boundaries first materialize that value. */
.macro CACHE_FIELD_GET name, keep=0, length=0
Lcache_\name:
    mov x4, x0
    mov x5, x1
    .if \length
    mov w3, #JS_ATOM_length
    .else
    ldr w3, [x20], #4
    .endif
    cmn x1, #1
    b.ne Lcache_field_primitive\@
    mov x9, x0
Lcache_field_proto\@:
    FIND_OWN_PROPERTY Lcache_field_missing\@
    tst w11, #JS_ASM_PROP_TMASK
    b.ne Lcache_field_slow\@
    ldp x0, x1, [x10]
    PROPS_DUP x0, x1
    b Lcache_field_result\@
Lcache_field_missing\@:
    ldrb w10, [x9, #JS_ASM_OBJECT_FLAGS]
    tbnz w10, #3, Lcache_field_slow\@
    ldr x9, [x12, #JS_ASM_SHAPE_PROTO]
    cbnz x9, Lcache_field_proto\@
    mov x0, #0
    mov x1, #3
    b Lcache_field_result\@
Lcache_field_slow\@:
    stp x4, x5, [x21, #-16]
    mov x1, x4
    mov x2, x5
    PROPS_CALL js_asm_rt_get
    cmp x1, #6
    b.eq Lexception
    ldp x4, x5, [x21, #-16]
Lcache_field_result\@:
    .if \keep
    stp x4, x5, [x21, #-16]
    add x21, x21, #16
    .else
    tbz x5, #63, Lcache_field_done\@
    ldur w9, [x4, #-4]
    subs w9, w9, #1
    stur w9, [x4, #-4]
    b.gt Lcache_field_done\@
    stp x4, x5, [x21, #-16]
    stp x0, x1, [sp, #-16]!
    mov x1, x4
    mov x2, x5
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x19
    CALL_C js_asm_destroy_value
    ldp x0, x1, [sp], #16
    .endif
Lcache_field_done\@:
    NEXT_CACHED
Lcache_field_primitive\@:
    cmn x1, #-JS_ASM_TAG_STRING
    b.eq Lcache_field_string\@
    cmn x1, #-JS_ASM_TAG_STRING_ROPE
    b.ne Lcache_field_slow\@
Lcache_field_string\@:
    cmp w3, #JS_ATOM_length
    b.ne Lcache_field_slow\@
    ldr w0, [x4]
    and w0, w0, #0x7fffffff
    mov x1, #0
    b Lcache_field_result\@
.endm
CACHE_FIELD_GET get_field
CACHE_FIELD_GET get_field2, 1
CACHE_FIELD_GET get_length, 0, 1

/* A dense indexed read consumes the cached integer key without spilling it.
 * Generic property/key semantics remain in the unchanged normal handler. */
.macro CACHE_ARRAY_GET name, keep=0
Lcache_\name:
    mov x3, x0
    mov x4, x1
    ldp x1, x2, [x21, #-32]
    .if !\keep
    mov x5, x1
    .endif
    DENSE_ARRAY_GET Lcache_array_miss\@, Lcache_array_typed\@
Lcache_array_result\@:
    .if !\keep
    // The successful guard proves an object receiver and integer key.
    ldur w9, [x5, #-4]
    subs w9, w9, #1
    stur w9, [x5, #-4]
    b.gt Lcache_array_done\@
    stp x3, x4, [x21, #-16]
    stp x0, x1, [sp, #-16]!
    mov x1, x5
    mov x2, #-1
    stp x20, x21, [x19, #JS_ASM_PC]
    mov x0, x19
    CALL_C js_asm_destroy_value
    ldp x0, x1, [sp], #16
Lcache_array_done\@:
    sub x21, x21, #16
    .endif
    NEXT_CACHED
Lcache_array_typed\@:
    adr x16, Lcache_array_miss\@
    adr x17, Lcache_array_result\@
    b Ltyped_array_get
Lcache_array_miss\@:
    stp x3, x4, [x21, #-16]
    b Lprop_array_slow_\name
.endm
CACHE_ARRAY_GET get_array_el
CACHE_ARRAY_GET get_array_el2, 1

/* One slot per byte value. Only listed consumers accept a register-owned top. */
.macro CACHE_TABLE_ENTRY name
    .if OP_\name == OP_push_i32
    .quad Lcache_load_push_i32
    .elseif OP_\name == OP_push_i8
    .quad Lcache_load_push_i8
    .elseif OP_\name == OP_push_i16
    .quad Lcache_load_push_i16
    .elseif OP_\name == OP_push_bigint_i32
    .quad Lcache_load_push_bigint_i32
    .elseif OP_\name == OP_push_minus1
    .quad Lcache_load_push_minus1
    .elseif OP_\name == OP_push_0
    .quad Lcache_load_push_0
    .elseif OP_\name == OP_push_1
    .quad Lcache_load_push_1
    .elseif OP_\name == OP_push_2
    .quad Lcache_load_push_2
    .elseif OP_\name == OP_push_3
    .quad Lcache_load_push_3
    .elseif OP_\name == OP_push_4
    .quad Lcache_load_push_4
    .elseif OP_\name == OP_push_5
    .quad Lcache_load_push_5
    .elseif OP_\name == OP_push_6
    .quad Lcache_load_push_6
    .elseif OP_\name == OP_push_7
    .quad Lcache_load_push_7
    .elseif OP_\name == OP_undefined
    .quad Lcache_load_undefined
    .elseif OP_\name == OP_null
    .quad Lcache_load_null
    .elseif OP_\name == OP_push_false
    .quad Lcache_load_push_false
    .elseif OP_\name == OP_push_true
    .quad Lcache_load_push_true
    .elseif OP_\name == OP_push_const
    .quad Lcache_load_push_const
    .elseif OP_\name == OP_push_const8
    .quad Lcache_load_push_const8
    .elseif OP_\name == OP_get_loc
    .quad Lcache_load_get_loc
    .elseif OP_\name == OP_get_loc8
    .quad Lcache_load_get_loc8
    .elseif OP_\name == OP_get_loc0
    .quad Lcache_load_get_loc0
    .elseif OP_\name == OP_get_loc1
    .quad Lcache_load_get_loc1
    .elseif OP_\name == OP_get_loc2
    .quad Lcache_load_get_loc2
    .elseif OP_\name == OP_get_loc3
    .quad Lcache_load_get_loc3
    .elseif OP_\name == OP_get_arg
    .quad Lcache_load_get_arg
    .elseif OP_\name == OP_get_arg0
    .quad Lcache_load_get_arg0
    .elseif OP_\name == OP_get_arg1
    .quad Lcache_load_get_arg1
    .elseif OP_\name == OP_get_arg2
    .quad Lcache_load_get_arg2
    .elseif OP_\name == OP_get_arg3
    .quad Lcache_load_get_arg3
    .elseif OP_\name == OP_dup
    .quad Lcache_load_dup
    .elseif OP_\name == OP_get_field
    .quad Lcache_get_field
    .elseif OP_\name == OP_get_field2
    .quad Lcache_get_field2
    .elseif OP_\name == OP_get_length
    .quad Lcache_get_length
    .elseif OP_\name == OP_get_array_el
    .quad Lcache_get_array_el
    .elseif OP_\name == OP_get_array_el2
    .quad Lcache_get_array_el2
    .elseif OP_\name == OP_put_array_el
    .quad Lcache_put_array_el
    .elseif OP_\name == OP_lnot
    .quad Lcache_lnot
    .elseif OP_\name == OP_add
    .quad Lcache_add
    .elseif OP_\name == OP_div
    .quad Lcache_div
    .elseif OP_\name == OP_neg
    .quad Lcache_neg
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
