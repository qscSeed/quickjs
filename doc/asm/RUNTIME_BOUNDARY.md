# Assembly / C runtime boundary

The production backend contains distinct assembly handlers for every runtime
opcode, not a universal one-op C interpreter. This table describes code
ownership, not runtime correctness or measured coverage.

## Owned by assembly

Instruction fetch and all immediate decoding; live PC and branch target
selection; normal value-stack pointer movement; integer/number fast paths;
stack permutations, local/reference access and tag checks; property/method
opcode sequencing and descriptors; lexical/global binding choice; reference
object rooting, attachment and ownership; iterator-call opcode sequencing;
ordinary JS call entry/return, argument preparation, frame switching and cleanup;
eval/constructor argument selection; return/yield/await
state; resource-disposal opcode state machine.

C runtime APIs still allocate and implement JavaScript semantics. Assembly
calls them through AAPCS64, so those paths have C calling-convention overhead.
Callbacks and runtime operations can recursively enter the interpreter.
Non-final releases and attached/detached closure-slot reads stay in assembly.
Only zero-count destruction crosses to `js_asm_destroy_value`; finalizers obey
the original C API restrictions. Ordinary data-property/prototype lookup and
existing dense-array access (including guarded in-capacity append) also stay
in assembly; accessors, exotic objects, holes, growth and failed guards use C.

## Existing operand-cell semantic algorithms retained in C

These are explicitly not rewritten in assembly:

- 25 arithmetic/coercion slow paths: `add`, `sub`, `mul`, `div`, `mod`, `pow`,
  `shl`, `sar`, `shr`, `and`, `or`, `xor`, `neg`, `not`, `inc`, `dec`, `plus`,
  `post_inc`, `post_dec`, `lt`, `lte`, `gt`, `gte`, `eq`, `neq`.
  Fixed wrappers call existing `js_add_slow`, `js_binary_arith_slow`,
  `js_binary_logic_slow`, `js_unary_arith_slow`, `js_post_inc_slow`,
  `js_relational_slow`, `js_eq_slow` and related routines. They can consume or
  rewrite operand cells and perform coercion. Assembly chooses the slow path
  and adjusts the live SP on success; cold exception unwind may change saved SP.
- Class construction for `define_class` and `define_class_computed` invokes
  the existing `js_op_define_class` using an explicit operand pointer.
- `append` invokes the existing `js_append_enumerate` with an explicit pointer.
- Seven iterator operations use existing `js_for_in_start`, `js_for_in_next`,
  `js_for_of_start` (sync/async), `js_for_of_next`, `js_for_await_of_next`, and
  `js_iterator_get_value_done`. These routines may populate operand cells;
  assembly owns the opcode's live stack-pointer movement.

Other nontrivial C runtime services include property/private-field APIs,
prototype and class metadata, atom conversion, coercion, object creation,
native/bound/proxy/generator/constructor calls and direct eval,
closures/arguments/import-meta creation,
reference allocation/capture/closing, iterator close, array construction,
resource-method lookup and suppressed-error creation. They are not a claim of
native-assembly implementation of those services.

The metadata helpers shield private C structure layouts. Boolean/type/strict
comparison helpers operate on explicit borrowed values; assembly performs
operand releases and result construction. The three local arithmetic slow
paths use temporary operand cells with the existing semantic operations;
local stores and reference ownership are handled by assembly.

`js_asm_exception` is deliberately a shared C runtime unwind path. It preserves
iterator-close sentinels, uncatchable exceptions, catch values and generator
exit distinction, then returns a continuation offset/action to assembly.
There is no production C opcode switch. The host oracle `js_asm_step` is behind
`CONFIG_ASM_INTERPRETER_TEST` and must not appear in a production object.

## What compile verification cannot establish

Assembly, linking, distinct handler addresses and no generic-fallback
relocations do not prove correct semantics, branch origins, register liveness,
exception PCs, ABI behavior under callbacks, refcount balance or performance.
The original patch was compile-only. Current Apple Silicon execution results
and remaining gaps are in [DARWIN_VALIDATION.md](DARWIN_VALIDATION.md).
Directed tests and partial opcode coverage do not establish production readiness.

## Ordinary JS call ABI

`call`, `call0`–`call3`, `call_method`, `tail_call` and `tail_call_method`
recognize ordinary bytecode functions and stay within the current assembly
invocation. The entry reproduces C's missing-argument copy/duplication,
undefined locals, captured-slot storage, caller-context interrupt polling,
realm selection and linked runtime frames. Return restores the parent and
branches to the original call handler's result continuation. It does not call
`JS_CallInternal` or re-enter `js_asm_run` for these callees.

The standard bytecode-function `JSStackFrame` is retained for C services,
backtraces, eval, arguments and captured-variable lifetime. Its pointers are
canonical: the ABI has no second copy of locals/arguments/bytecode/constants,
context/runtime/counter pointers or current function value. Runtime and dispatch
are invariant across internal calls; context is live in x28 and recoverable
from the function's realm. Cold interrupt/overflow/exception handling, captured
slot closing and zero-count destruction remain semantic C operations. This is
not a claim that function bodies can never call C.

Constructors, apply/eval, iterator/runtime callback invocations and nonordinary
callable classes retain their existing semantic entry. This change covers the
ordinary call opcodes, not every possible JavaScript invocation mechanism.
