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

/* Indexed reads share the verified LLVM semantics in both storage modes. */
LLVM_cache_get_array_el
LLVM_cache_get_array_el2

LLVM_cache_nop
LLVM_cache_drop
LLVM_cache_nip
LLVM_cache_nip1
LLVM_cache_dup
LLVM_cache_dup1
LLVM_cache_dup2
LLVM_cache_dup3
LLVM_cache_insert2
LLVM_cache_insert3
LLVM_cache_insert4
LLVM_cache_perm3
LLVM_cache_perm4
LLVM_cache_perm5
LLVM_cache_swap
LLVM_cache_swap2
LLVM_cache_rot3l
LLVM_cache_rot3r
LLVM_cache_rot4l
LLVM_cache_rot5l
LLVM_cache_push_bigint_i32

LLVM_cache_goto
LLVM_cache_goto16
LLVM_cache_goto8
LLVM_cache_if_true
LLVM_cache_if_false
LLVM_cache_if_true8
LLVM_cache_if_false8
LLVM_cache_lnot
LLVM_cache_is_undefined_or_null
LLVM_cache_is_undefined
LLVM_cache_is_null
LLVM_cache_typeof_is_undefined
LLVM_cache_typeof_is_function

LLVM_cache_catch
LLVM_cache_get_loc_check
LLVM_cache_get_loc_checkthis
LLVM_cache_get_var_ref_check
LLVM_cache_gosub
LLVM_cache_put_loc_check
LLVM_cache_put_loc_check_init
LLVM_cache_put_var_ref_check
LLVM_cache_put_var_ref_check_init
LLVM_cache_ret
LLVM_cache_return
LLVM_cache_return_undef
LLVM_cache_set_loc_check
LLVM_cache_set_loc_uninitialized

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

/* Shared service/result and suspension IR entries. */
LLVM_cache_push_atom_value
LLVM_cache_private_symbol
LLVM_cache_object
LLVM_cache_push_empty_string
LLVM_cache_fclosure
LLVM_cache_fclosure8
LLVM_cache_rest
LLVM_cache_delete_var
LLVM_cache_invalid
LLVM_cache_iterator_check_object
LLVM_cache_for_in_start
LLVM_cache_for_in_next
LLVM_cache_for_of_start
LLVM_cache_for_await_of_start
LLVM_cache_for_of_next
LLVM_cache_for_await_of_next
LLVM_cache_iterator_get_value_done
LLVM_cache_return_async
LLVM_cache_initial_yield
LLVM_cache_yield
LLVM_cache_yield_star
LLVM_cache_async_yield_star
LLVM_cache_await
LLVM_cache_using_dispose_init

/* Shared fixed-service and invocation IR entries. */
LLVM_cache_add_brand
LLVM_cache_call
LLVM_cache_call0
LLVM_cache_call1
LLVM_cache_call2
LLVM_cache_call3
LLVM_cache_call_method
LLVM_cache_define_array_el
LLVM_cache_define_field
LLVM_cache_define_private_field
LLVM_cache_get_private_field
LLVM_cache_get_super
LLVM_cache_import
LLVM_cache_instanceof
LLVM_cache_put_private_field
LLVM_cache_regexp
LLVM_cache_set_home_object
LLVM_cache_set_name
LLVM_cache_set_name_computed
LLVM_cache_tail_call
LLVM_cache_tail_call_method

/* Shared cell/global binding resolution. */
LLVM_cache_get_var
LLVM_cache_get_var_undef
LLVM_cache_put_var
LLVM_cache_put_var_init

/* Shared post-update, conversion and constructor checks. */
LLVM_cache_check_ctor
LLVM_cache_check_ctor_return
LLVM_cache_post_dec
LLVM_cache_post_inc
LLVM_cache_set_proto
LLVM_cache_throw
LLVM_cache_to_object
LLVM_cache_to_propkey

LLVM_cache_push_this
LLVM_cache_special_object

/* Composite decoders, class/spread and resource method IR. */
LLVM_cache_append
LLVM_cache_check_brand
LLVM_cache_copy_data_properties
LLVM_cache_define_class
LLVM_cache_define_class_computed
LLVM_cache_throw_error
LLVM_cache_using_check

/* Atom-resource property pipelines. */
LLVM_cache_delete
LLVM_cache_get_super_value
LLVM_cache_in
LLVM_cache_private_in
LLVM_cache_put_super_value

LLVM_cache_put_field
LLVM_cache_put_array_el

LLVM_cache_close_loc
LLVM_cache_make_loc_ref
LLVM_cache_make_arg_ref
LLVM_cache_make_var_ref_ref
LLVM_cache_make_var_ref
LLVM_cache_typeof
LLVM_cache_iterator_next
LLVM_cache_using_dispose
LLVM_cache_using_dispose_async
LLVM_cache_using_dispose_merge
LLVM_cache_using_dispose_end
LLVM_cache_get_ref_value
LLVM_cache_put_ref_value
LLVM_cache_define_method
LLVM_cache_define_method_computed
LLVM_cache_with_get_var
LLVM_cache_with_put_var
LLVM_cache_with_delete_var
LLVM_cache_with_make_ref
LLVM_cache_with_get_ref
LLVM_cache_nip_catch
LLVM_cache_iterator_close
LLVM_cache_iterator_call
LLVM_cache_array_from
LLVM_cache_apply
LLVM_cache_eval
LLVM_cache_apply_eval
LLVM_cache_init_ctor

LLVM_cache_call_constructor

LLVM_cache_get_array_el3
LLVM_cache_add_loc
LLVM_cache_inc_loc
LLVM_cache_dec_loc
