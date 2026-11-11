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
