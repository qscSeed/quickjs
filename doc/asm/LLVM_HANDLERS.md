# LLVM handler migration (historical checkpoint)

This document records the earlier string-built IR and extracted-fragment
implementation. It is superseded by the [typed handler compiler](HANDLER_COMPILER.md),
which links native LLVM objects and supports standard instrumentation PGO.
The implementation details and benchmark numbers below refer to that earlier
checkpoint, not to the current compiler.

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
checks every instruction before insertion: no machine-stack access, writes to preserved registers, calls, indirect
control flow or unrecognized assembler directives. Numeric fragments may only
read the declared operand cells through the live VM SP; other uses of that
register, pair loads exceeding an operand cell, stores and writeback are rejected.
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
4. Apply generated register names across the remaining handwritten families
   and verify identical machine code.
5. Migrate remaining ownership-sensitive handlers family by family (array
   stores, bindings, iterators, control), keeping call frames and C bridges in
   assembly. Each family needs raw bytecode, ownership, interrupt/reentry tests
   and performance evidence before enabling it.

The migration must report remaining handwritten families explicitly. Source
coverage is not runtime coverage; no claim of full Test262 or Linux execution
follows from compiling a handler.

LLVM references: [IR and inline assembly](https://llvm.org/docs/LangRef.html),
[AArch64 register reservation](https://github.com/llvm/llvm-project/blob/main/llvm/lib/Target/AArch64/AArch64Features.td).

## Build and inspect

AArch64 builds now require Python 3 and an LLVM Clang supporting AArch64
`reserve-xN` features. Apple Clang 21 is the tested compiler. The C backend
still uses the ordinary C toolchain without running the handler generator.
Compiler diagnostics or unknown fragment instructions fail generation.

```sh
make check-asm-layout
make -j6 OBJDIR=.obj-llvm CONFIG_ASM_AARCH64=y test-asm
# Separate ordinary-stack configuration (build sequentially):
make -j6 OBJDIR=.obj-llvm-plain CONFIG_ASM_AARCH64=y CONFIG_ASM_TOS_CACHE= test-asm
python3 -m unittest discover -s tools/asmgen -p 'test_*.py'
python3 tools/asm-coverage.py --generated-dir .obj-llvm/generated \
  --object .obj-llvm/quickjs-asm-aarch64.o --native-object .obj-llvm/quickjs.o \
  --objdump "$(xcrun --find llvm-objdump)" --json
```

Set `LLVM_CLANG=/path/to/clang` to choose the build-time LLVM compiler.
`OBJDIR/generated/handlers.ll`, `handlers.s`, and `manifest.json` retain the
IR, raw compiler assembly and compiler/operation metadata for inspection.
The audited include uses format-neutral instructions; the enclosing assembler
still selects ELF or Mach-O symbols, relocations and unwind metadata.
`make regen-asm-layout` updates the checked-in contract header after edits.

Stage 2 validation: both ordinary and cached modes pass the ten upstream
suites and all directed ASM suites preceding the known async iterator-close
failure. Each passes 9,101 raw-bytecode checks, 244 ownership checks, 34 interrupt
checks, and 210 JS-call checks. The cached object audit finds all 250 distinct
handlers, 237 normal handlers with private dispatch, and no C opcode oracle.
The full `test-asm` target still exits nonzero at the pre-existing `for await`
assertion; it is not reported as a passing complete suite.

Stage 3 extends the shared descriptions to 25 numeric operations (integer and
floating arithmetic, shifts/bit operations, comparisons, negation, complement,
increment/decrement and unary plus), plus the three field reads: 28 opcodes,
56 entry fragments across the two stack modes. Cache-table overrides are now
generated from this operation list and stack effects are checked against
`quickjs-opcode.h`. Other handlers and complex slow semantic services remain
explicitly handwritten; this is a staged migration, not full replacement.

The differential transcript runs 16,399 cases covering overflow, negative zero,
NaN, shifts beyond 31, coercions, errors, BigInt, shape collisions, prototypes,
accessors, proxies and method receivers. Frozen ordinary/cached ASM and generated
ordinary/cached binaries produce checksum `3225258874`. This checksum is asserted
by `tests/test_asm_codegen.js`; raw opcode, ownership and upstream tests remain
separate checks.

The first seven migrated opcodes have a serial three-round fixed-work comparison
under [benchmarks/llvm-handlers/stage2-serial](benchmarks/llvm-handlers/stage2-serial).
Median time changes against the matching frozen baseline are Richards -0.09%
ordinary/-0.56% cached and Typescript -0.66% ordinary/-1.08% cached. These small
local differences do not establish a general speedup. Initial exploratory runs
that overlapped compilation are excluded from the checked-in comparison.

Register safety uses supported compiler reservation features plus mandatory
instruction auditing. LLVM does not expose `reserve-x19`, `reserve-x29` or
`reserve-x30`; any occurrence of these registers in a fragment is rejected.
No compiler frame or callee-save sequence is removed to make a fragment pass.

Stage 4 applies the same generated register aliases to all handwritten families,
including dispatch, call frames and C bridges. The ordinary and cached `__text`
sections are byte-identical before/after this mechanical change. Remaining
handwritten handlers now consume the shared register/layout ABI while their
semantic migration remains staged.

ASan+UBSan runs pass the directed suites (including the 16,399-case transcript,
9,101 raw-bytecode checks and 244 ownership checks) up to the same known async
iterator-close failure, with no sanitizer diagnostics. Sanitizers instrument C
runtime code, not the generated/handwritten machine-code memory accesses.
The complete assembled backend also compiles for AArch64 Linux ELF; Linux
runtime execution is not claimed.

## Extending the migration

Add an `Operation` in `tools/asmgen/operations.py`, including its stack effect
and ownership behavior, then implement its LLVM computation and explicit miss
continuation. Invoke the ordinary/cache macros in the corresponding handler
family. The cache-table entry is generated automatically. An operation's
`pop`/`keep` declaration must match `quickjs-opcode.h`; mismatches fail generation.
Keep C helper entry/exit and finalizer materialization in explicit assembly
continuations. Do not bypass the instruction audit to accept a compiler spill.

The remaining 222 opcode bodies are currently handwritten:

| Family | Remaining |
| --- | ---: |
| Base values and control flow | 49 |
| Stack, locals, arguments and references | 51 |
| Arithmetic, comparisons and type operations | 12 |
| Properties, classes and objects | 35 |
| Bindings | 17 |
| Iterators and with-environment operations | 17 |
| Calls, exceptions, generators and disposal | 41 |

The next semantic wave should start with indexed reads and ordinary property
stores, then value movement and bindings. Preserve typed-array continuations,
result duplication before receiver destruction, old-value-before-receiver
release ordering, reentry and exception stack state when migrating them.

For each wave, freeze the prior binary before rebuilding and run the same
serialized bytecode on both binaries. The existing `tools/octane-bytecode.c`
loader can be linked against each variant's `libquickjs.a`. The new comparison
driver checks backend identity, all 21 bytecode file hashes, all benchmark
results and loader counters, and rotates variant order across serial rounds:

```sh
python3 tools/bench-asm-codegen.py .obj-evidence/full-comparison \
  --bytecode-dir /path/to/the/same/bytecode \
  --plain base-plain=/path/to/frozen/plain-runner \
  --plain llvm-plain=/path/to/generated/plain-runner \
  --cached base-tos=/path/to/frozen/cached-runner \
  --cached llvm-tos=/path/to/generated/cached-runner --rounds 3
```

Benchmark outputs retain binary/source/bytecode SHA-256, per-run results,
medians, ratios and variation. Build and validate before starting serial
measurements; do not overlap compilation with benchmark runs.

Numeric fragments use `preserve_nonecc` only as a compiler container with no
function parameters. Empty fixed-register inline-asm outputs describe the live
cached top and VM SP without emitting moves. Operand loads stay inside guarded
integer/float blocks, so LLVM can emit direct integer or FP loads from the VM
stack. Results are explicitly pinned to x0/x1 with empty inline-asm inputs, independent
of the container return convention. The container returns void, is never called,
and its `ret` still becomes inline dispatch.
VM/platform register reservation and read/write auditing remain mandatory.
Branch-weight metadata is a layout hint for the numeric fallback after the
integer fast path; it does not change guards or represent a measured PGO profile.

A first full diagnostic exposed eager integer-to-double conversion and GPR/FP
shuffles in float-heavy code. That version is excluded from acceptance results.
Guarded loads/conversions and the direct VM operand interface remove this extra
work. [LLVM's calling-convention reference](https://llvm.org/docs/LangRef.html#calling-conventions)
describes the compiler container convention; it is not a runtime ABI addition.

Final three-round full Octane comparison (12/12 successful processes): ordinary
total-score median 7840 vs 7628 (+2.78%), cached 7975 vs 8040 (-0.81%).
Component regressions remain, particularly NavierStokes; the detailed
[validation and performance report](benchmarks/llvm-handlers/README.md) includes
all component medians, variation, raw runs and hashes. No general speedup or
regression-free migration is claimed.
