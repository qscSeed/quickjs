/* Native value movement and ownership handlers. Included inside js_asm_run.
 * Each opcode owns its dispatch tail. JSValue is { payload, tag }.
 * Calls use AAPCS64 (state=x0, JSValue=x1/x2), preserve JS_ASM_REG_STATE-JS_ASM_REG_CONTEXT,
 * and never rely on volatile registers surviving a helper.
 */

LLVM_plain_drop

LLVM_plain_nip

LLVM_plain_nip1

LLVM_plain_dup2

LLVM_plain_dup3

LLVM_plain_dup1

LLVM_plain_insert2

LLVM_plain_insert3

LLVM_plain_insert4

LLVM_plain_perm4

LLVM_plain_rot4l

LLVM_plain_perm5

LLVM_plain_rot5l

LLVM_plain_put_loc

LLVM_plain_put_loc8

LLVM_plain_put_loc0

LLVM_plain_put_loc1

LLVM_plain_put_loc2

LLVM_plain_put_loc3

LLVM_plain_set_loc

LLVM_plain_set_loc8

LLVM_plain_set_loc0

LLVM_plain_set_loc1

LLVM_plain_set_loc2

LLVM_plain_set_loc3

LLVM_plain_put_arg

LLVM_plain_put_arg0

LLVM_plain_put_arg1

LLVM_plain_put_arg2

LLVM_plain_put_arg3

LLVM_plain_set_arg

LLVM_plain_set_arg0

LLVM_plain_set_arg1

LLVM_plain_set_arg2

LLVM_plain_set_arg3

LLVM_plain_get_var_ref

LLVM_plain_get_var_ref0

LLVM_plain_get_var_ref1

LLVM_plain_get_var_ref2

LLVM_plain_get_var_ref3

LLVM_plain_put_var_ref

LLVM_plain_put_var_ref0

LLVM_plain_put_var_ref1

LLVM_plain_put_var_ref2

LLVM_plain_put_var_ref3

LLVM_plain_set_var_ref

LLVM_plain_set_var_ref0

LLVM_plain_set_var_ref1

LLVM_plain_set_var_ref2

LLVM_plain_set_var_ref3

LLVM_plain_set_loc_uninitialized
