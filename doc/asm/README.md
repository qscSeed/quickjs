# AArch64 threaded interpreter

Patch base: [qscSeed/quickjs](https://github.com/qscSeed/quickjs), commit
`712e8c0ca26949477c38f91dbaf955cc48e2f261`.
Applied here to `7d1c13c5d8f8c6b32893786ed35cdcebd88194d2`, preserving that
checkout's value tags and compiler/runtime baseline.

## Current scope and status

This is an opt-in bytecode interpreter, not a JIT. It now builds and runs
natively on Apple Silicon/macOS, in addition to its ELF assembly target.
See [DARWIN_VALIDATION.md](DARWIN_VALIDATION.md) for current execution results,
the constructor-call fix, 213/249 observed valid opcodes, and the known
`for await` failure shared with the pristine C baseline. A subsequent
[offline-bytecode Octane comparison](OCTANE_BYTECODE.md) passed all ten measured
runs, but the assembly backend's median total score was 15.9% lower than C.
A later [pristine-C follow-up and cause analysis](PERFORMANCE_CAUSES.md)
reproduced a 15.3% score regression with no IC changes.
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
including coercion, property lookup, allocation, calls, class/iterator helpers
and exception unwinding. **This is not a claim that all JavaScript semantics
are implemented in assembly.** In particular, pre-existing arithmetic and
class/iterator runtime routines may consume or rewrite operand cells. See
[RUNTIME_BOUNDARY.md](RUNTIME_BOUNDARY.md) for the explicit boundary.

## Control ownership

`js_asm_run` owns the live PC in x20 and value SP in x21. Assembly decodes
immediates, advances PC, selects normal branches, computes catch/resume targets,
and exits on return/suspension. Each normal handler expands its own `NEXT`
fetch/indirect `BR` site; shared cold exception/exit paths do not dispatch normal
opcodes. The read-only relative dispatch table has 256 entries in `.rodata`
(ELF) or `__TEXT,__const` (Mach-O).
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
use underscore-prefixed C symbols; handlers are alternate entries within one
unwind region. The original C interpreter is the default. This is a private
ABI, not a stable embedder API.

| Register | Meaning |
| --- | --- |
| x19 | JSAsmState pointer |
| x20 | Live PC, pointing to the operand immediately after fetch |
| x21 | JSValue SP, one past the top |
| x22 | Relative dispatch table |
| w23 | Current opcode |
| x24 | Current function bytecode base |
| x25 / x26 / x27 | Locals / arguments / constants |
| x28 | Current realm interrupt-counter address |
| x0-x17 | Scratch and AAPCS64 C arguments/results |
| x18 | Untouched, platform-reserved |
| x29 / x30 | Machine frame / link registers |

The entry frame is 128 bytes and saves x19-x30. Two 16-byte scratch slots start
at offsets 96 and 112. The machine stack remains 16-byte aligned. Temporary
call frames have CFI; the property/iterator portions anchor CFA to x29
when they use dynamic scratch space. C calls preserve x19-x28 by AAPCS64.

JSValue payload is at +0, tag at +8. This fork's refcount is at **payload - 4**,
not the classic QuickJS object header. Layouts/tags/flags used by assembly have
C static assertions. `quickjs-asm.h` defines the accessed state-field offsets.
PC/SP are published before callbacks or throwing runtime calls. Runtime calls
do not assign the live PC. Ordinary releases often still cross the C ABI;
only inlined fast paths avoid that cost.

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
python3 tools/asm-coverage.py \
  --object .obj-aarch64/quickjs-asm-aarch64.o \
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
