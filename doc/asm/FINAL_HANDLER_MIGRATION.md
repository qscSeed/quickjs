# Final handler migration

Start from accepted215 (`4f7f642`), retaining repaired stack maps, split bytecode
branches, private call dispatch and binding ABI. C runtime/ABI sources stay
unchanged. Ordinary and cached handlers share their operation descriptions.

| Count | Batch | Correctness | Performance gate |
|---:|---|---|---|
| 215 | starting baseline | 97 compiler checks,14200 raw per mode | retained non-PGO control |
| 217 | writable own fields and dense-array stores |103 compiler checks,14292 raw per mode | next multi-batch checkpoint |

The heap store installs the moved value before releasing the replaced owner.
New directed cases cover field/array stores, cached predecessors, aliasing, exact
reference counts and finalizers that inspect the installed value and cached cell.
Fresh array initialization requires the append edge itself to dominate the store
and an index+1 count update, so an existing slot cannot silently lose its owner.
The first native smoke caught a test-fixture property/shape pointer mix-up; the
fixture was corrected and both modes pass. No new semantic C call is introduced.

Each small source batch receives correctness smoke. Performance is measured
serially at coverage checkpoints, preserving the215 binary as the cumulative
control. No full-program PGO, LTO or static branch weights are used.

## Typed multi-service protocols:228

Eleven closure-reference, typeof, iterator-next and disposal operations use one
typed graph in both modes. LLVM regions are split only at existing fixed C
semantic calls. Bounded scratch cells persist values/resources across those
boundaries; only the thin bridges touch the native scratch-frame SP. The graph
checks definite initialization, C signatures, owning temporary transfers, equal
owner sets at joins and guarded disposal of null/exception results. Normal
calls remain absent from generated handler objects. No opcode C dispatcher is
introduced. Native audit checks exact scratch-frame entry/exit and protected
register access. Profiled ELF compilation also passes.

106 compiler/native checks and both modes'14292 raw/16399 differential/210 call
checks pass, plus upstream language (including resource disposal), closure and
constructor suites. Count228 is a correctness checkpoint; frozen215 remains
the cumulative performance control while the next batch is prepared.

## Final source batch:250/250

The remaining22 primary handlers now have shared typed descriptions, including
reference get/set, methods, dynamic with-environment lookup, iterator close and
call, catch cleanup, array construction, apply/eval, constructor entry and local
arithmetic. The registry has250 generated handlers and zero remaining primary
opcode bodies. Obsolete property/dense/typed-array and iterator-call assembly
bodies are removed. Both storage modes use the same descriptions.

Local arithmetic retains no-call integer and float fast paths and the existing
in-place string concatenation service. Coercion scratch cells have explicit
layout, ownership transfer and C-written output declarations. Consuming calls
invalidate their input cells; undeclared output reads are rejected. Numeric
replacement requires the true guard edge itself to dominate the store. The
constructor frame template preserves native JS entry/return, receiver ownership
and the existing fixed C bridge;2855 base constructions still have zero C base
constructor fallbacks. There is no new per-bytecode C dispatcher.

The250 count describes opcode handlers, not elimination of every assembly
instruction: dispatch, native/JS call frames, exception and C bridge machinery
remain. Existing arithmetic C bridges still contain the legacy reference-equality
shortcut and boolean finalizer-preservation convention. Complex language
algorithms continue in their existing fixed C services. No C runtime/ABI source
was changed. The additional current-function offset is checked against the real
C struct with a compiler static assertion, without changing the generated header.

110 compiler/native tests pass, including instrumented ELF generation. Both
native modes pass14292 raw checks,16399 differential cases (checksum3225258874),
210 call checks,1738 TOS cases,56 binding cases,40 numeric and64 new protocol
cases. Additional ownership244 and interrupt/reentry34 checks pass per mode.
Language, closure, loop, builtin (with --std), BigInt, constructors, truthy,
apply, cached property, indexed, fast-path and comparison suites pass.

The broader interpreter integration suite is **not wholly green**: ordinary mode
has its existing for-await close-order failure; cached mode stops earlier on
object rest destructuring. Both failures were reproduced using the frozen215
binary, with identical diagnostics, and are recorded separately. This batch does
not establish full Test262 conformance. Native execution is macOS AArch64; ELF
is compile/instrumentation/audit coverage.

The intermediate228 Octane run is preserved in checkpoint228. Its identical
cached215 control varied8527→7573 (11.2%), so it cannot establish a performance
change. The final250 checkpoint will compare serially against the frozen215
control, without concurrent builds/tests. No full-program PGO is run.
