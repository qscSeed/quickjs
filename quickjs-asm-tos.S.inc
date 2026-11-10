/* Experimental one-value cache. x0/x1 own [SP-16]; JS_ASM_REG_CACHE_DISPATCH is its dispatch table.
 * Every unsupported consumer spills before entering its ordinary handler.
 * Numeric misses likewise materialize the unmodified input before fallback.
 */
Lcache_flush:
    stp x0, x1, [JS_ASM_REG_SP, #-16]
    b Lcontrol_invalid
    nop // retain the original three-word cold entry

.macro CACHE_SPILL_ENTRY name
Lcache_spill_\name:
    stp x0, x1, [JS_ASM_REG_SP, #-16]
    b handler_\name
.endm
#define DEF(id, size, pop, push, f) CACHE_SPILL_ENTRY id
#define def(id, size, pop, push, f)
#include "quickjs-opcode.h"

/* A fixed miss target avoids an additional polymorphic indirect dispatch. */
.macro CACHE_MISS name
Lcache_miss_\name:
    stp x0, x1, [JS_ASM_REG_SP, #-16]
    b handler_\name
.endm
LLVM_cache_add
LLVM_cache_sub
LLVM_cache_mul
LLVM_cache_div

LLVM_cache_mod
LLVM_cache_pow
LLVM_cache_and
LLVM_cache_or
LLVM_cache_xor
LLVM_cache_shl
LLVM_cache_sar
LLVM_cache_shr
LLVM_cache_lt
LLVM_cache_lte
LLVM_cache_gt
LLVM_cache_gte
LLVM_cache_eq
LLVM_cache_neq
LLVM_cache_strict_eq
LLVM_cache_strict_neq
LLVM_cache_neg
LLVM_cache_not
LLVM_cache_inc
LLVM_cache_dec
LLVM_cache_plus

LLVM_cache_push_minus1
LLVM_cache_push_0
LLVM_cache_push_1
LLVM_cache_push_2
LLVM_cache_push_3
LLVM_cache_push_4
LLVM_cache_push_5
LLVM_cache_push_6
LLVM_cache_push_7
LLVM_cache_undefined
LLVM_cache_null
LLVM_cache_push_false
LLVM_cache_push_true
LLVM_cache_push_i8
LLVM_cache_push_i16
LLVM_cache_push_i32
LLVM_cache_get_loc
LLVM_cache_get_loc8
LLVM_cache_get_loc0
LLVM_cache_get_loc1
LLVM_cache_get_loc2
LLVM_cache_get_loc3
LLVM_cache_get_arg
LLVM_cache_get_arg0
LLVM_cache_get_arg1
LLVM_cache_get_arg2
LLVM_cache_get_arg3
LLVM_cache_get_var_ref
LLVM_cache_get_var_ref0
LLVM_cache_get_var_ref1
LLVM_cache_get_var_ref2
LLVM_cache_get_var_ref3
LLVM_cache_push_const
LLVM_cache_push_const8


.macro CACHE_BRANCH name, width, invert
Lcache_\name:
    cmp x1, #3
    b.hi Ltruthy_cached_\name
    .if \width == 1
    ldrsb x9, [JS_ASM_REG_PC]
    .else
    ldrsw x9, [JS_ASM_REG_PC]
    .endif
    .if \invert
    cbnz w0, Lcache_not_taken\@
    .else
    cbz w0, Lcache_not_taken\@
    .endif
    add JS_ASM_REG_PC, JS_ASM_REG_PC, x9
    b Lcache_branch_done\@
Lcache_not_taken\@:
    add JS_ASM_REG_PC, JS_ASM_REG_PC, #\width
Lcache_branch_done\@:
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    POLL_NEXT
    CACHE_MISS \name
.endm
CACHE_BRANCH if_true, 4, 0
CACHE_BRANCH if_false, 4, 1
CACHE_BRANCH if_true8, 1, 0
CACHE_BRANCH if_false8, 1, 1

LLVM_cache_put_loc
LLVM_cache_put_loc8
LLVM_cache_put_loc0
LLVM_cache_put_loc1
LLVM_cache_put_loc2
LLVM_cache_put_loc3
LLVM_cache_set_loc
LLVM_cache_set_loc8
LLVM_cache_set_loc0
LLVM_cache_set_loc1
LLVM_cache_set_loc2
LLVM_cache_set_loc3
LLVM_cache_put_arg
LLVM_cache_put_arg0
LLVM_cache_put_arg1
LLVM_cache_put_arg2
LLVM_cache_put_arg3
LLVM_cache_set_arg
LLVM_cache_set_arg0
LLVM_cache_set_arg1
LLVM_cache_set_arg2
LLVM_cache_set_arg3
LLVM_cache_put_var_ref
LLVM_cache_put_var_ref0
LLVM_cache_put_var_ref1
LLVM_cache_put_var_ref2
LLVM_cache_put_var_ref3
LLVM_cache_set_var_ref
LLVM_cache_set_var_ref0
LLVM_cache_set_var_ref1
LLVM_cache_set_var_ref2
LLVM_cache_set_var_ref3

LLVM_cache_get_field
LLVM_cache_get_field2
LLVM_cache_get_length

/* A dense indexed read consumes the cached integer key without spilling it.
 * Generic property/key semantics remain in the unchanged normal handler. */
.macro CACHE_ARRAY_GET name, keep=0
Lcache_\name:
    mov x3, x0
    mov x4, x1
    ldp x1, x2, [JS_ASM_REG_SP, #-32]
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
    stp x3, x4, [JS_ASM_REG_SP, #-16]
    stp x0, x1, [sp, #-16]!
    mov x1, x5
    mov x2, #-1
    stp JS_ASM_REG_PC, JS_ASM_REG_SP, [JS_ASM_REG_STATE, #JS_ASM_PC]
    mov x0, JS_ASM_REG_STATE
    CALL_C js_asm_destroy_value
    ldp x0, x1, [sp], #16
Lcache_array_done\@:
    sub JS_ASM_REG_SP, JS_ASM_REG_SP, #16
    .endif
    NEXT_CACHED
Lcache_array_typed\@:
    adr x16, Lcache_array_miss\@
    adr x17, Lcache_array_result\@
    b Ltyped_array_get
Lcache_array_miss\@:
    stp x3, x4, [JS_ASM_REG_SP, #-16]
    b Lprop_array_slow_\name
.endm
CACHE_ARRAY_GET get_array_el
CACHE_ARRAY_GET get_array_el2, 1

/* One slot per byte value. Only listed consumers accept a register-owned top. */
.macro LEGACY_CACHE_TABLE_ENTRY name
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
    .elseif OP_\name == OP_get_array_el
    .quad Lcache_get_array_el
    .elseif OP_\name == OP_get_array_el2
    .quad Lcache_get_array_el2
    .elseif OP_\name == OP_put_array_el
    .quad Lcache_put_array_el
    .elseif OP_\name == OP_lnot
    .quad Lcache_lnot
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
