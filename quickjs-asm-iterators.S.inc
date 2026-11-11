/* x29 is the fixed js_asm_run frame base; native temporary pushes do not
 * change CFA. Keep root-frame CFA for the following included handlers. */
.cfi_def_cfa x29, 128
HIDDEN js_asm_iter_bad_nip
HIDDEN js_asm_iter_bad_object
HIDDEN js_asm_iter_close
HIDDEN js_asm_iter_for_await_of_next
HIDDEN js_asm_iter_for_await_of_start
HIDDEN js_asm_iter_for_in_next
HIDDEN js_asm_iter_for_in_start
HIDDEN js_asm_iter_for_of_next
HIDDEN js_asm_iter_for_of_start
HIDDEN js_asm_iter_iterator_get_value_done
HIDDEN js_asm_iter_stack_base
HIDDEN js_asm_rt_atom_value
HIDDEN js_asm_rt_call
HIDDEN js_asm_rt_call_free
HIDDEN js_asm_rt_delete_nothrow
HIDDEN js_asm_rt_get
HIDDEN js_asm_rt_has
HIDDEN js_asm_rt_return_method
HIDDEN js_asm_rt_set
HIDDEN js_asm_rt_strict
HIDDEN js_asm_rt_throw_method
HIDDEN js_asm_rt_undefined_ref
HIDDEN js_asm_rt_unscopable
/* Native with-environment branching and iterator protocol handlers. */


LLVM_plain_with_get_var

LLVM_plain_with_put_var

LLVM_plain_with_delete_var

LLVM_plain_with_make_ref

LLVM_plain_with_get_ref

LLVM_plain_for_in_start

LLVM_plain_for_in_next

LLVM_plain_for_of_start

LLVM_plain_for_await_of_start

LLVM_plain_for_of_next

LLVM_plain_for_await_of_next

LLVM_plain_iterator_get_value_done

LLVM_plain_iterator_check_object

LLVM_plain_iterator_close

LLVM_plain_nip_catch

LLVM_plain_iterator_next

LLVM_plain_iterator_call

.cfi_def_cfa x29, 128
