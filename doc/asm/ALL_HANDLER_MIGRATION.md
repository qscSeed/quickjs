# Complete handler migration

The requested end state is generated IR for all bytecode handlers while
retaining explicit dispatch, JS-frame, exception-unwind and C ABI boundaries.
Opcode coverage is counted separately from auxiliary native continuations.
No wrapping an existing assembly handler and calling it “migrated” is accepted.

The accepted repair sequence is tracked separately in
[LAYERED_MIGRATION_BASELINES.md](LAYERED_MIGRATION_BASELINES.md). Historical
candidate coverage and correctness below do not establish performance acceptance.

## Batch 1: stack transformations and short BigInt constants

This batch moves 21 descriptions from handwritten assembly into the shared
typed IR: all 20 stack transformations (including nop/drop) and
`push_bigint_i32`. Coverage increases from 96 to 117 descriptions, leaving
132 valid opcodes and `invalid` (133 slots) for the subsequent batches.

Stack operations are authored as bottom-to-top owner maps using logical input
slots. Lowering handles plain and cached storage. A surviving input owner moves
exactly once; duplicate outputs require separate retain tokens; removed inputs
are released before their original stack layout changes. Verification rejects
substituted input owners, unretained duplicates and leaked retained copies.
Short BigInt constants sign-extend the encoded i32 payload to i64 explicitly.

Only zero-count destruction crosses the existing C boundary. A generated
bridge materializes any cached owner, calls the existing destructor once and
tail-jumps to a common IR continuation for drop/nip/nip1. These three functions
read only surviving materialized owners and never release the consumed owner
again. Native auditing distinguishes them from opcode entries and rejects
access to consumed cells or to the stale cached-top cell. Normal fast paths
add no calls, compiler stack frames or implicit callee-save manipulation.

Both storage modes pass 12,557 raw-bytecode checks, including all stack layouts
with reference inputs, exact retain counts, last-owner finalizer observations
and poisoned cached cells. Both also pass 16,399 differential cases (checksum
3225258874), 210 JS-call, 244 ownership and 34 interrupt checks, all 11 directed
JS suites and ten upstream suites. All 65 compiler/build checks pass, including
Mach-O/ELF object checks. Comprehensive integration still reaches the same
known `for await` close-order failure; it is not reported as passing.

The plain module contains 120 audited functions and the cached module 237:
the opcode entries plus the three common continuations. Both audits find zero
normal calls/returns. A tighter operand-read audit produces identical native
text to the validated cached executable. This batch uses O3 handlers, ordinary
C flags, no PGO/LTO, and default LLVM tail duplication. No performance gain is
claimed before the combined migration benchmark.

[Batch 1 evidence](benchmarks/all-handler-migration-20261110/stage1/validation.json).
