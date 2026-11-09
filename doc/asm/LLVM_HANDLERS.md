# LLVM handler migration

Worktree branch: `refactor/aarch64-llvm-handlers`, baseline `21542da`.
The original working tree's uncommitted changes are outside this branch.

The migration keeps the current threaded dispatch, JS call frames, exception
continuations and C semantic services. Generated fragments are inserted inside
`js_asm_run`; there is no function call or return per generated opcode.

## Source of truth and boundary

`tools/asmgen/contract.json` defines private offsets, tags, registers and
ownership. `quickjs-asm-layout.h` is generated from it, used by both assembly
and C, and checked by the existing C static assertions and bitfield checks.
`quickjs-asm.h` owns the C state declaration. Changing a layout requires
updating the contract and passing its C assertions.

LLVM kernels borrow their operands. Numeric success replaces non-reference
operands. A miss preserves the original owned operands for the existing
semantic helper. Property lookup duplicates the borrowed result before the
receiver is released; cached ownership is materialized before callbacks,
exceptions or destruction. No LLVM kernel calls C or publishes PC/SP.

LLVM emits leaf fragments with VM/platform registers reserved. The generator
checks every instruction before insertion: no machine-stack access, callee
save use, calls, indirect control flow or unrecognized assembler directives.
Only local branches and declared miss continuations are allowed. The compiler's
`ret` is replaced with the operation's inline stack/dispatch continuation.
The compiler-produced function is never linked as a separately called handler.
Unsupported code generation fails the build; it is never silently accepted.

## Stages

1. Unify the ABI/layout contract without changing dispatch behavior.
2. Migrate numeric arithmetic and named property reads using the same operation
   definitions for ordinary and register-top entries. Validate both modes
   against baseline tests and identical serialized benchmark bytecode.
3. Extend the same numeric descriptions to shifts, bit operations and numeric
   comparisons; leave reference equality/coercion in existing cold services.
4. Migrate remaining ownership-sensitive handlers family by family (array
   stores, bindings, iterators, control), keeping call frames and C bridges in
   assembly. Each family needs raw bytecode, ownership, interrupt/reentry tests
   and performance evidence before enabling it.

The migration must report remaining handwritten families explicitly. Source
coverage is not runtime coverage; no claim of full Test262 or Linux execution
follows from compiling a handler.

LLVM references: [IR and inline assembly](https://llvm.org/docs/LangRef.html),
[AArch64 register reservation](https://github.com/llvm/llvm-project/blob/main/llvm/lib/Target/AArch64/AArch64Features.td).
