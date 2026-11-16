# AArch64 threaded interpreter

Patch base: [qscSeed/quickjs](https://github.com/qscSeed/quickjs), commit
`712e8c0ca26949477c38f91dbaf955cc48e2f261`.
Applied here to `7d1c13c5d8f8c6b32893786ed35cdcebd88194d2`, preserving that
checkout's value tags and compiler/runtime baseline.

## Handler compiler

The [small handler compiler](HANDLER_COMPILER.md) now compiles typed operation
semantics to native LLVM objects, sharing ordinary and cached implementations.
It verifies CFG/types/SSA/tag guards/ownership, audits machine code and supports
standard LLVM instrumentation PGO. It currently owns 96 runtime slots; 154
remain handwritten. The earlier [fragment migration](LLVM_HANDLERS.md) is a
historical checkpoint, superseded by this compiler.

## Current scope and status

This is an opt-in bytecode interpreter, not a JIT. It now builds and runs
natively on Apple Silicon/macOS, in addition to its ELF assembly target.
See [DARWIN_VALIDATION.md](DARWIN_VALIDATION.md) for current execution results,
the constructor-call fix, 213/249 observed valid opcodes, and the known
`for await` failure shared with the pristine C baseline. At the initial checkpoint `722b69f`, the
[offline-bytecode Octane comparison](OCTANE_BYTECODE.md) passed all ten measured
runs, but the assembly backend's median total score was 15.9% lower than C.
A later [pristine-C follow-up and cause analysis](PERFORMANCE_CAUSES.md)
reproduced a 15.3% score regression with no IC changes.
The subsequent [optimization stages](OPTIMIZATION.md) restore ordinary-property
and dense-array fast paths, inline reference releases and closure reads, and
reduce dispatch/addressing/spill work. A later
[reprofiled optimization](REPROFILE_OPTIMIZATION.md) adopts direct conditionals
and native comparison/binding paths. In three fresh rounds, median total
scores are pristine C 7342, earlier ASM 6788 and final ASM 7482 (+10.2% over
earlier ASM; +1.9% over C, insufficient to establish a stable C-relative win).
Richards/Typescript retain -6.3%/-5.1% C-relative gaps at that historical
checkpoint. Those results predate the current default single-value stack cache.
The subsequent [JS call ABI](JS_CALL_ABI.md) keeps ordinary bytecode-function
call/return in one assembly invocation and removes duplicated frame state.
Its measurements are separate from the historical scores above. A subsequent
[call-path audit](CALL_PATH_AUDIT.md) removes redundant state publication and
parent-frame reads; the remaining regression is not fully attributed.
The [cached-consumer checkpoint](CACHE_CONSUMERS.md) subsequently exceeds both
baselines in total score, while leaving several components below C. Current
[numeric, constructor and indexed-path work](NUMERIC_INDEXED_PATHS.md) pursues
the stricter requirement that every component exceed both baselines; that
requirement is not yet established.
The [cached unary/store and short apply follow-up](CACHE_APPLY_PATHS.md)
removes more stack traffic and temporary argument-list allocations. Its six
full rounds still leave CodeLoad and NavierStokes gaps; the strict target
remains active.
No BOLT result is claimed. [VALIDATION.md](VALIDATION.md) is the older
Linux compile-only record, not the current native runtime validation.

All 250 runtime slots (249 valid instructions plus `invalid`) have distinct
AArch64 handlers. The 19 compiler-only instructions that overlap short opcode
values are excluded. The six unused byte values trap through `invalid`.

| Handler family | Slots |
| --- | ---: |
| Base values and control flow | 49 |
| Stack, local, argument and reference movement | 51 |
| Arithmetic, comparisons and type operations | 37 |
| Properties, classes and object operations | 38 |
| Checked/global bindings and reference creation | 17 |
| Iterators and with-environment operations | 17 |
| Calls, exceptions, generators and resource disposal | 41 |
| Total | 250 |

This replaces the earlier 49-native/201-C-stub prototype. There is no
`js_asm_step` call, generic opcode fallback, or C opcode switch in the production
AArch64 backend. The C opcode oracle is compiled only for
`CONFIG_ASM_INTERPRETER_TEST`, a separate host test model.

The handlers contain operand decoding, value-stack movement, fast paths,
branching and ownership transitions. Complex JavaScript services still use C,
including coercion, exceptional property lookup, allocation, special calls, class/iterator helpers
and exception unwinding. **This is not a claim that all JavaScript semantics
are implemented in assembly.** In particular, pre-existing arithmetic and
class/iterator runtime routines may consume or rewrite operand cells. See
[RUNTIME_BOUNDARY.md](RUNTIME_BOUNDARY.md) for the explicit boundary.

## LLVM code generation migration

The [handler compiler](HANDLER_COMPILER.md) centralizes layout, register ABI,
root frame and ownership contracts and generates 96 numeric, field/indexed-read and frame handlers
from shared ordinary/cached semantics. LLVM objects are audited and linked
directly; normal dispatch branches straight to their native symbols without an
additional per-bytecode call. The [frequency-directed migration](FREQUENCY_MIGRATION.md)
prioritizes the remaining stages using measured execution counts. The latest
[indexed-read migration](INDEXED_IR_MIGRATION.md) covers dense and numeric typed arrays.
AArch64 builds require Python 3.10+, LLVM Clang (`LLVM_CLANG`, tested with Apple
Clang 21) and `llvm-objdump`. The default C backend retains its usual compiler
requirements.

## Control ownership

`js_asm_run` owns the live PC in x20 and value SP in x21. Assembly decodes
immediates, advances PC, selects normal branches, computes catch/resume targets,
and resumes the parent frame on an internal JS return. Only a root return or
suspension exits to C. Each normal handler expands its own `NEXT`
fetch/indirect `BR` site; shared cold exception/exit paths do not dispatch normal
opcodes. The dispatch table has 256 absolute handler pointers in `.data.rel.ro`
(ELF) or `__DATA_CONST,__const` (Mach-O), relocated by the loader.
No writable executable memory is used.

- `goto*` and `if_*` displacements are relative to the first operand byte.
- `with_*` displacements are relative to the label field at opcode + 5.
- `gosub` pushes the next-instruction offset. `ret` checks its tag and bounds.
- `catch` offset zero remains the iterator-close sentinel.
- `goto*` and `if_*`, including untaken branches, poll the interrupt counter.
- Exception unwinding is a cold C runtime service. It returns a catch offset;
  assembly adds it to the bytecode base and resumes dispatch.

## Internal register ABI

Little-endian AArch64 ELF and Darwin/Mach-O with 16-byte JSValue are supported.
Windows, big-endian AArch64 and NaN-boxed layouts are rejected. Darwin calls
use underscore-prefixed C symbols. Handwritten handlers are alternate entries
within the root unwind region; generated functions inherit its root frame rules. The original C interpreter is the default. This is a private
ABI, not a stable embedder API.

| Register | Meaning |
| --- | --- |
| x19 | Unused by generated handlers; no dedicated state/JS-function FP register |
| x20 | Live PC, pointing to the operand immediately after fetch |
| x21 | JSValue SP, one past the top |
| x22 | Absolute handler-pointer table |
| x23 | Cache dispatch table in cached mode; w23 is the opcode in plain mode |
| x24 | Runtime, unchanged across internal calls in both modes |
| x25 / x26 / x27 | Locals / arguments / constants |
| x28 | Current JSContext; interrupt counter accessed at a checked fixed offset |
| x0 / x1 | Owned top value in cached mode; C arguments/results at materialized boundaries |
| x2-x17 | Scratch and AAPCS64 C arguments/results; w9 fetches cached-mode opcodes |
| x18 | Untouched, platform-reserved |
| x29 / x30 | Root C unwind anchor / native link register |

The VM owns a 304-byte C entry frame: the live 176-byte state prefix and a
128-byte C callee-save area. The C `JSAsmState` is copied in/out once at that
boundary. Internal JS calls use the existing 272-byte fixed header followed by
copied arguments/locals/operand slots; they do not repeat the C prologue.
Normal dispatch addresses the current state at native SP. A temporary C bridge
addresses it at SP plus its declared scratch size; child initialization receives
the parent base in ABI lane 0 and derives the child from current SP. Both layouts and base rules live in
`tools/asmgen/contract.json` and `frames.py`. No JS-function FP register is
assigned or reserved for future use. The existing x29 anchors root C unwind
rules (CFA=x29+128), including through nested JS calls. C helpers preserve
x20-x28 by AAPCS64. See [entry-frame evidence](benchmarks/entry-frame-20261113/README.md)
and [JS_CALL_ABI.md](JS_CALL_ABI.md).

JSValue payload is at +0, tag at +8. This fork's refcount is at **payload - 4**,
not the classic QuickJS object header. Layouts/tags/flags used by assembly have
C static assertions. `quickjs-asm.h` defines the accessed state-field offsets.
PC/SP are published before callbacks or throwing runtime calls. Runtime calls
do not assign the live PC. Non-final reference releases stay in assembly; actual destruction uses C.
Ordinary bytecode dispatch has no C argument marshaling or state publication.

## Build and validation usage

For native Apple Silicon builds and runtime checks, see
[DARWIN_VALIDATION.md](DARWIN_VALIDATION.md). The following cross commands
only compile the Linux target.

Use a dedicated object directory and sequential configurations within one
checkout. A configuration stamp forces recompilation when flags/compiler
change. Final executable names are shared, so do not run multiple configurations
in parallel within one checkout.

```sh
make -j4 OBJDIR=.obj-aarch64 CONFIG_ASM_AARCH64=y \
  CROSS_PREFIX=aarch64-linux-gnu- all
# Compile and link test programs, without executing them:
make -j4 OBJDIR=.obj-aarch64 CONFIG_ASM_AARCH64=y \
  CROSS_PREFIX=aarch64-linux-gnu- \
  .obj-aarch64/test_asm_raw .obj-aarch64/test_asm_interrupt
python3 tools/asm-coverage.py --generated-dir .obj-aarch64/generated \
  --object .obj-aarch64/quickjs-asm-aarch64.o \
  --handler-object .obj-aarch64/generated/handlers.o \
  --native-object .obj-aarch64/quickjs.o --json
```

The cross build uses a host-built `host-qjsc` to generate embedded bytecode/C
sources; it does not execute the target `qjsc`. `CONFIG_ASM_TRACE=y` is optional
instrumentation, not enabled in the normal build. ASM normal/PIC/debug/non-LTO/
fuzz object rules are supplied. `CONFIG_ASM_AARCH64` and
`CONFIG_ASM_INTERPRETER_TEST` are mutually exclusive.

`JS_GetInterpreterBackend()` identifies the selected backend as `c`,
`aarch64-asm` or `host-reference`. No backend identity is evidence of execution.

## Files and verification limits

- `quickjs-asm-aarch64.S`: frame, dispatch, cold continuations and table.
- `quickjs-asm-*.S.inc`: substantive opcode bodies, organized by family.
- `quickjs-asm-dispatch.h` and family registries: one entry per runtime opcode.
- `quickjs-asm-bridge.inc` / `*-runtime.inc`: runtime API and exception boundary.
- `quickjs-interpreter.inc`: original C cases shared by default C and host oracle.
- `tools/asm-coverage.py`: registry/object audit plus optional **measured** trace
  reporting. It never infers runtime coverage from a C case list.
- `tests/test_asm_*`: directed runtime suites; the complete integration suite
  still exposes a pre-existing async iterator-close failure.

Historical host tests for the earlier stub prototype are retained under
`history/`, clearly separated. They do not validate the rewritten handlers.
The source assumes valid compiler-produced bytecode, like upstream; it does
not add a general verifier for untrusted serialized bytecode. Current
functional/ABI execution coverage and limits are recorded separately. Full
Test262 and unwinder execution remain unverified; the measured performance
evidence is limited to the documented local Octane comparisons.

## Optimization checkpoint

This initial implementation establishes opcode coverage and the private
register/C-runtime boundary. It does not preserve every original C fast path.
In particular, ordinary properties and dense-array accesses enter generic
runtime APIs, reference-counted releases often call C before testing for final
destruction, and closure-slot address lookup uses a metadata helper. The
runtime wrappers keep private object layouts and complex JavaScript behavior
in C; that boundary is a bring-up choice, not a requirement for those hot cases.

The pristine-C bytecode comparison shows a 15.3% median Octane score regression.
Source review and independent sampling support prioritizing these extra hot
runtime boundaries, but no controlled ablation has assigned a fraction of the
total regression to each cause. Compact raw measurements are checked in under
[benchmarks/bytecode-20261108](benchmarks/bytecode-20261108/README.md).

The next optimization pass should restore the original normal-property and
dense-array fast paths, inline common reference-count decrements and closure-slot
loads, and keep generic C services for actual slow cases and final destruction.
Any private layout offsets added to assembly need matching C static assertions.
Preserve the original ownership, exception, callback and reentry ordering, then
repeat the same bytecode comparison. No such performance tuning is included
in this checkpoint.

## Single-value top cache

`make CONFIG_ASM_AARCH64=y` enables the cache by default and identifies the
backend as `aarch64-asm-tos`. Use `CONFIG_ASM_TOS_CACHE=` to select the plain
`aarch64-asm` mode. The default C interpreter is unchanged. Trace builds disable
the cache and identify as `aarch64-asm`.

The cache owns the top value in x0/x1; SP includes its reserved slot. x22/x23
hold the normal/cached dispatch tables and x24 always holds the runtime. The
opcode is temporary in w9, freeing x23 for the cache table. C entry pairs realm
and constant-pool reads; ordinary JS entry/return reuse the invariant runtime.

Loads/constants and integer results enter cached dispatch. Numeric operations,
comparisons, primitive conditional branches, local/argument stores, ordinary
property reads and dense-array indexed reads consume the register top directly.
Property and array results can remain cached. Generic getters/proxies, key
conversion and final destruction first materialize the values they expose.
Calls, exceptions, polling and suspension retain the established materialized
stack protocol.

A cached value followed by another base load is stored at an entry immediately
before that load's ordinary handler. Execution then falls through, avoiding the
old separate spill stub's extra branch. The normal dispatch skips that entry.
Other unsupported consumers retain their spill path. There is no runtime cache
flag checked on each dispatch. This is one cached value, not a fully cached
operand stack.

See [cached-consumer optimization](CACHE_CONSUMERS.md) for controls, correctness
scope and the current complete-bytecode comparison. The earlier
[execution-only tuning](EXECUTION_TUNING.md) is the `c064083` checkpoint; its
numbers are not the current candidate's performance result.

## Compact-call entry inlining experiment

`make CONFIG_ASM_AARCH64=y ASM_INLINE_CALLS=y` composes call0..call3 guards,
frame sizing and borrowed-argument initialization into their LLVM handlers.
The generator spelling is `--inline-compact-calls`. Both interpreter modes
share the same algorithm; padding and other call formats retain shared IR.
Trace mode retains the existing entry. The option is off by default: cached
small-call microbenchmarks improve, but full Octane is essentially flat and
the multiple-local diagnostic has a regression risk. The default generated
text is verified unchanged. See the [implementation, checks and complete
measurements](benchmarks/inline-call-20261113/README.md).

The [11/14 expanded comparison](benchmarks/inline-call-suite-20261114/README.md)
records both non-PGO Octane and the JetStream JavaScript subset, including all
samples and existing async-iterator-close / cached destructuring integration
failures reproduced by the default engines. No overall performance baseline
is advanced.

## Mainline optimization migration

The accepted port includes source-span caching, RegExp dispatch, ordinary
property definitions, GC callback specialization, primitive TypedArray writes
and String/array prototype reads from c03dec8 / 442c5c5. Shared IR already
handles double add/mul; an extra shortcut was withdrawn after a regression.
Captured branch composition is available with `ASM_CAPTURED_FUSION=y`
(generator `--fuse-captured-branches`) but remains off by default after full
suite case regressions. All 250 handlers remain IR-generated with either setting.

The [migration inventory](MAINLINE_OPTIMIZATION_PORT.md) and [final default
verification](benchmarks/mainline-default-20261114/README.md) link source,
correctness and measured-control identity. Complete non-PGO Octane medians
are +3.53% plain / +2.86% cached versus pre-port; a separate cached confirmation
is +2.71%. The [GC execution review](GC_EXECUTION_REVIEW.md) records fixed-heap
CPU/phase controls and additional rejected candidates. GC thresholds and
trigger policy are unchanged; no parallel collector or general pause bound
is claimed.

The [11/16 whole-program PGO measurement](benchmarks/whole-program-pgo-20261116/README.md)
uses the current default with independently trained C and handler profiles.
Four full alternating rounds give +1.91% plain / +2.70% cached versus same-batch
non-PGO controls. PGO remains opt-in. The report also rechecks the actual older
8800-range binary: its runtime code/data matches the rebuilt default and both
score around 8600–8700 in the direct current-batch anchor control. Historical
and current absolute totals must not be mixed to estimate the PGO effect.
