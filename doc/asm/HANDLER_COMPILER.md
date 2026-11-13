# Bytecode handler compiler

`tools/handlerc.py` is a small compiler for the existing threaded AArch64 VM.
Its source language is a typed Python embedded DSL. Authors describe values,
branches, loops, layout fields and ownership; they do not write LLVM strings,
SSA names, physical registers or separate cache-mode algorithms.

All 250 valid opcode descriptions share plain and cached lowering. Native
call-frame and post-service algorithms are also IR; physical dispatch,
register/SP commits, C ABI bridges and root save/restore remain assembly.
The [complete migration work](ALL_HANDLER_MIGRATION.md) records the successive
batches. The current frame layout is described in
[entry-frame evidence](benchmarks/entry-frame-20261113/README.md).
The [frequency-directed migration](FREQUENCY_MIGRATION.md) records the measured
priority, frame ownership rules and correctness/performance evidence.

The [indexed-read migration](INDEXED_IR_MIGRATION.md) shares dense and numeric
typed-array paths, receiver lifetime and key consumption between both modes.

The [plain stack commit follow-up](STACK_COMMIT_LOWERING.md) combines result
stores and VM-SP updates at the audited exit boundary, while retaining default
LLVM tail duplication and exact reference-count wrapping semantics.

## Pipeline and files

```text
operations.py + contract.json + opcode/atom registries
    -> typed handler IR
    -> CFG / type / SSA / tag / ownership verification
    -> plain and cached LLVM lowering
    -> standard Clang -O3 -> handlers.o
    -> inherited-frame CFI normalization and machine-code audit
    -> link with existing dispatch / frame / C bridge assembly
```

| Source | Responsibility |
| --- | --- |
| `tools/asmgen/operations.py` | Shared operation semantics and stack effects |
| `tools/asmgen/control_flow.py` | Branch, ToBoolean and type-predicate semantics |
| `tools/asmgen/ir.py` | Typed builder, CFG, layout schema and verifier |
| `tools/asmgen/contract.json` | Private layout, tags, registers, root frame and ownership contract |
| `tools/asmgen/frames.py` | State prefix, SP-relative base policy and C bridge publication |
| `tools/asmgen/backend.py` | Storage-mode lowering, dispatch exits, LLVM/debug metadata |
| `tools/asmgen/bridges.py` | Explicit cold C/VM boundary assembly and entry aliases |
| `tools/asmgen/objectfile.py` | ELF64/Mach-O section/symbol view and DWARF normalization |
| `tools/asmgen/audit.py` | Actual machine instructions, operand accesses and relocations |
| `tools/asmgen/compiler.py` | Driver, registry checks, caching and artifact publication |
| `tools/handlerc.py` | Verify, inspect, compile and standard PGO training commands |

The native LLVM IR compilation uses `-O3` in both storage modes, including
profile-generation/use builds. The C runtime keeps its existing Makefile
optimization flags. Changing this driver invalidates the handler artifact
fingerprint; the selected command is recorded in each generated manifest.
The [O2/O3 comparison](HANDLER_O3.md) records correctness, generated code size
and complete-suite results for both storage modes.

The root frame definition now feeds both the assembly entry's save/restore/CFI
and the generated handlers' inherited CFI. C static assertions continue checking
the private object/state layouts. A root frame change must preserve the calling
protocol, rather than merely changing a generated constant.

For example, numeric addition is authored with guarded typed operands and
checked arithmetic:

```python
condition = both_integers(g, a, b)
g.branch(condition, integer, floating)
g.at(integer)
av, bv = g.read(a, 'int'), g.read(b, 'int')
value, overflow = g.checked('add', av, bv)
g.guard(g.compare('eq', overflow, c(False, I1)), floating)
g.finish(value)
```

The actual shared implementation handles other arithmetic operators as well.
Property lookup uses typed object/shape/property pointers, checked block merges
for prototype/hash-chain loops, and `load_value(..., receiver)` followed by
`retain`. Terminal lowering performs receiver release after retaining the
result. A final destructor runs through the existing assembly/C boundary.

## What verification establishes

The compiler rejects malformed CFGs, unterminated or unreachable blocks,
foreign SSA values, uses without dominance, incorrectly typed operations,
incomplete merge inputs, invalid layout base types and typed operand reads
without dominating tag guards. It tracks exact live owner sets across CFG
joins. Borrowed property results need a retain before commit; extra owned
temporaries cannot leak, a retain token cannot be assigned a different value,
and a slow exit must still own exactly the original operands.

This is a compiler for trusted handler descriptions and valid QuickJS-produced
bytecode. It is not a memory-safety proof: raw address calculations and the C
semantic services remain trusted. Current owner transitions cover retained
property results and terminal input cleanup, not arbitrary mid-handler C calls,
allocation or all future opcode families. A new kind of effect needs explicit
IR/verifier/lowering support and runtime tests.

The normal path is reached by the existing dispatch table's branch directly
to the native symbol. There is no new entry trampoline, `BL`, `RET`, per-opcode
C wrapper or general opcode fallback. Explicit exits inline the next dispatch
or branch to an existing cold semantic boundary. Native object auditing rejects
undeclared native-stack accesses or SP changes, calls/returns outside native
continuation boundaries, protected-register use, undeclared VM
stores and escaping branches/relocations. Register exhaustion fails the build
rather than accepting spills or a compiler prologue.

Clang's machine outliner is disabled with the standard
`-mllvm -enable-machine-outliner=never` option: it can otherwise introduce calls
after LLVM IR optimization, including in a profile-use build. The object audit
checks the resulting machine code independently of that option.

The backend emits ordinary LLVM functions with explicit jump exits and
`unreachable`, not artificial returns. Cached input is represented by ordinary
x0/x1 function parameters, so profiling instrumentation preserves its liveness.
VM SP and native SP are obtained with standard `llvm.read_register`. Ordinary
state loads are LLVM GEP/load operations based on native SP, with no state
snapshot MOV or dedicated state register. Temporary frame sizes are explicit;
child initialization receives its parent in ABI lane 0. x27 holds the constant pool. The linked object keeps
LLVM's profiling, debug and unwind sections. No compiler assembly is parsed;
no return or machine instruction is rewritten. No LLVM fork is needed.

Each generated handler inherits the root x29-based unwind rules. LLVM may move
instructions before the inline CFI directives. The object pass verifies the
complete expected root rule sequence and replaces only preceding DWARF PC
advances with same-size NOPs. It changes no instruction, section offset or
relocation. Runtime unwinder execution is still outside the validated scope.

## Build and inspect

Python 3.10+, an AArch64 LLVM Clang and `llvm-objdump` are required for ASM
builds. Apple Clang 21 is tested. `llvm-profdata` is needed for training.
The ordinary C backend does not invoke this compiler. ELF cross-compilation
is tested; native runtime validation is on Apple Silicon/macOS.

```sh
python3 tools/handlerc.py verify
python3 tools/handlerc.py show add get_field
python3 tools/handlerc.py compile add get_field --mode tos \
  --output-dir .obj-inspect/generated
python3 tools/handlerc.py compile add --mode plain \
  --target aarch64-unknown-linux-gnu --output-dir .obj-inspect-elf/generated

make test-asm-codegen
make -j6 OBJDIR=.obj-hc CONFIG_ASM_AARCH64=y qjs
TZ=UTC make OBJDIR=.obj-hc CONFIG_ASM_AARCH64=y test
TZ=UTC make OBJDIR=.obj-hc CONFIG_ASM_AARCH64=y test-asm
# Select the ordinary stack implementation; build configurations sequentially.
make -j6 OBJDIR=.obj-hc-plain CONFIG_ASM_AARCH64=y CONFIG_ASM_TOS_CACHE= qjs
```

Generated files are `handlers.ll`, linkable `handlers.o`, bridge-only
`quickjs-asm-generated.S.inc`, `source-map.json` and `manifest.json`.
The native DWARF line table maps back to the operation descriptions; the JSON
map preserves IR instruction/source associations. The manifest records input
hashes, stack/ownership effects, exits, compiler command and machine/CFI audits.
A per-output-directory lock serializes compiler invocations. Compilation and
validation happen in staging; the manifest is published last. Failed
compilation leaves accepted files intact. Missing/corrupted artifacts are
rebuilt when the compiler driver is invoked. Make tracks source/config/profile
changes and recreates deleted native objects/includes.

Audit the complete linked symbol registry, or its two components:

```sh
python3 tools/asm-coverage.py --generated-dir .obj-hc/generated \
  --object qjs --native-object .obj-hc/quickjs.o --json
python3 tools/asm-coverage.py --generated-dir .obj-hc/generated \
  --object .obj-hc/quickjs-asm-aarch64.o \
  --handler-object .obj-hc/generated/handlers.o \
  --objdump "$(xcrun --find llvm-objdump)" --json
```

`CONFIG_ASM_TRACE=y` keeps its existing instrumentation and selects plain
storage. PIC/debug/non-LTO/fuzz variants link the same audited native object.
The generated handlers themselves are optimized at O2 in these variants.
The C side retains its selected debug/sanitizer flags; generated handler loads
are currently not sanitizer-instrumented.

## Static branch hints

The backend currently comments out emission of hand-authored `2000:1` branch
weights. DSL `likely` annotations remain available in the semantic IR, but
uninstrumented generated LLVM input has no `!prof`/`branch_weights` metadata.
Profile-use builds obtain measured weights from LLVM's standard PGO pass.
LLVM's ordinary optimization heuristics remain enabled. The compiler manifest
records `static_branch_hints: false` and a regression check verifies that the
input IR contains no artificial profile metadata.
The [four-way cached PGO experiment](HANDLER_STATIC_HINTS_PGO.md) records
correctness, machine-code comparisons and measured score variation.

## Standard PGO

The handler object uses LLVM's standard instrumentation profiles. Training
builds contain counter sections; profile-use/release builds do not. The
compiler makes stale/missing profile diagnostics fatal. Reuse requires matching
function identities and CFG hashes, just as for ordinary LLVM code. An old C
interpreter profile or an arbitrary earlier handler profile is not automatically
compatible. This is normal profile compatibility, not a custom format.

Build configurations share the top-level executable/library names; copy a
training executable if it must survive the next build. Keep builds sequential.

```sh
LLVM_PROFILE_FILE="$PWD/.obj-hc-train/build-%p.profraw" \
  make -j6 OBJDIR=.obj-hc-train CONFIG_ASM_AARCH64=y ASM_PGO_GENERATE=y qjs
python3 tools/handlerc.py train --binary ./qjs \
  --manifest .obj-hc-train/generated/manifest.json \
  --output .obj-hc-profiles/workload.profdata \
  --workload tests/test_asm_codegen.js \
  --workload tests/test_asm_cached_properties.js
make -j6 OBJDIR=.obj-hc-use CONFIG_ASM_AARCH64=y \
  ASM_PGO_USE="$PWD/.obj-hc-profiles/workload.profdata" qjs
```

`train` creates a fresh raw-profile directory, runs workloads, merges with
standard `llvm-profdata`, requires nonzero generated-handler counts and saves
commands/logs/checksums/counts next to the profile. Arbitrary instrumented
runners work too, e.g. `train --binary RUNNER --output FILE -- --run BYTECODE_DIR`.
For production tuning, train on representative bytecode workloads. Test-only
training establishes correctness of the toolchain, not a performance benefit.

`ASM_PGO_GENERATE` / `ASM_PGO_USE` instrument/use profiles for generated
handlers only. `PGO_GENERATE` / `PGO_USE` apply standard LLVM PGO to all target
C translation units and automatically include generated handlers when ASM is
enabled. Do not combine the two interfaces. Use matching Clang/LLVM tools.
Remaining handwritten assembly receives no LLVM branch-profile optimization.
PGO does not optimize across the inline dispatch assembly boundary. This
interface does not enable LTO or change the private register ABI.

For example, a whole-program training build and profile-use build are:

```sh
LLVM_PROFILE_FILE="$PWD/.obj-program-train/build-%p-%m.profraw" \
  make -j6 OBJDIR=.obj-program-train CONFIG_ASM_AARCH64=y PGO_GENERATE=y qjs
python3 tools/handlerc.py train --binary ./qjs \
  --manifest .obj-program-train/generated/manifest.json \
  --output .obj-program-profiles/workload.profdata \
  --workload tests/test_asm_codegen.js
make -j6 OBJDIR=.obj-program-use CONFIG_ASM_AARCH64=y \
  PGO_USE="$PWD/.obj-program-profiles/workload.profdata" qjs
```

Choose representative workloads for performance tuning. The experiment also
collects the compiler/test executable profiles separately, then merges them
with the Octane profile using standard `llvm-profdata`. A single qjs workload
alone need not exercise qjsc's command-line code. Unprofiled C functions retain
standard compiler fallback behavior; mismatched CFG diagnostics are fatal.
Updating a profile file at the same path changes the build configuration hash
and rebuilds the C objects. Handwritten `.S` files and cross-build host tools
are not C-profile-instrumented. Instrumented qjsc propagates the profile-runtime
link flag when generating a standalone executable against its instrumented
static runtime.
The [whole-program PGO experiment](WHOLE_PROGRAM_PGO.md) compares the C+handler
scope with handler-only PGO using the same profile and identical handler objects.
The [O3 whole-program follow-up](WHOLE_PROGRAM_O3_PGO.md) measures the current
96-description compiler with fresh profiles and alternating-order controls.

## Bytecode branch shape

The repair branch also emits five cached-only complex-truthiness continuations;
the shared-continuation count above describes ordinary storage. Per-mode native
counts and accepted performance evidence are in
[LAYERED_MIGRATION_BASELINES.md](LAYERED_MIGRATION_BASELINES.md).

Describe a bytecode branch as control flow with separate terminal paths, rather
than selecting a PC offset as a value. Conditional-select lowering lengthens the
condition-to-next-bytecode dependency and removes branch history used by threaded
dispatch prediction. Both outcomes retain private audited dispatch tails. The
fallthrough path advances PC immediately; only the taken path reads a signed
relative offset. Native checks inspect actual BR sites and conditional-select
instructions; compact source/IR size alone is not performance evidence.

## Migration procedure

Add typed semantic/effect support first, then describe a family once and lower
both storage modes. Validate generated object ABI, raw bytecode behavior,
ownership, exceptions/reentry and existing JS tests. Compare the same serialized
benchmark inputs before enabling the family, and commit each stage separately.
Retain dispatch, JS frame protocols and semantic C services at their explicit
boundaries. Compiler/source checks alone do not establish behavioral coverage.

The compiler's runtime and benchmark validation is recorded in
[HANDLER_COMPILER_VALIDATION.md](HANDLER_COMPILER_VALIDATION.md).
The prior string-generator/extracted-fragment design and its old measurements
remain in [LLVM_HANDLERS.md](LLVM_HANDLERS.md) as historical evidence.

## Repaired binding lowering

The repair branch emits direct C ABI binding arguments. Continuations reread the
immutable u16 operand at PC-2 only on paths that need another service; ordinary
cell assignment neither saves an index on the native stack nor reloads it after
metadata lookup. The native audit permits exactly this declared read, and an
object-mutation check rejects an altered offset. Reference-first getter CFG
exposes disjoint reference/TDZ cases and allows LLVM to form LDP without extra
inline assembly, volatile memory accesses or branch weights.

Call-path performance candidates (result caching, frame metadata and cleanup
alignment) remain experimental; the active call-result materialization protocol
is unchanged. [Measurements and rejected patches](benchmarks/entry-frame-20261113/cached-result-focus/README.md).

JetStream 2.2 JavaScript-subset validation covers 54 workloads in old/current
and original-C cohorts, with frozen binaries and unmodified workload validation.
[Protocol, per-case results and limits](benchmarks/jetstream-20261113/README.md).
