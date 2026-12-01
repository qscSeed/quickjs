# Partial repair of feedback encoding cost

Parent: `a62a602`. Accepted baseline remains `68a1166`; this is not performance acceptance.

The extra feedback-operand pass previously allocated a temporary PC map for every function and repeatedly grew/copied an output buffer despite already knowing its final size. Reserve that output once. For raw functions below 256 bytes, use a bounded 1 KiB stack map; larger functions keep the heap path. Tests compile real functions of exactly 255 and 256 raw bytes and validate both sides. This changes compiler work, not the handler ABI or bytecode semantics.

All 21 Octane bytecode outputs are byte-identical to `a62a602` in both modes. Handler objects are unchanged. C and both native modes pass 53,330 encoding checks; both ASan C-engine/native builds pass the same checks. Existing feedback/named/prototype/megamorphic tests pass. Both new native images complete the full pinned test262 run with the same 19/52,644 errors, 47 exclusions and 903 skips; error records remain byte-identical to frozen pristine upstream. The preceding format checkpoint separately ran full C test262 with the same exact parity.

A separate post-validation compiler-clock diagnostic measures encoding at about 489 ns per completed function, versus 576 ns before this repair (−15.1%). Resolver time decreases from about 1674 to 1582 ns/function. Shortening remains about 141 ns/function, versus 51 ns before feedback operands. Adaptive iteration counts differ; these clocks explain compiler work and are not acceptance scores.

Three serial rotating rounds of **isolated CodeLoad**, with both old shared-cache and explicit-vector controls:

| Mode | Shared-cache control | Explicit slots before repair | Allocation repair | Repair vs explicit slots | Repair vs shared-cache |
|---|---:|---:|---:|---:|---:|
| Plain | 42911.86 | 37869.75 | 38698.30 | +2.19% | −9.82% |
| TOS cache | 42956.32 | 37837.31 | 38853.79 | +2.69% | −9.55% |

These are geometric means of three original CodeLoad scores. All original checks pass and each process reports 21 bytecode loads, zero source loads. The original source hashes and version-5/version-6 input sets remain frozen. Do not compare these absolute isolated scores with full-suite component scores. No compile, test or diagnostic work overlaps the timing batch.

The repair is useful but incomplete. The full Octane +0.78%/+0.69% vector results in FEEDBACK-VECTOR.md were measured **before** this allocation repair; a new whole-suite score is not inferred from this isolated improvement. Preserve both frozen artifact sets (`.obj-ic-vector`, `.obj-ic-vector-alloc`).

Next remove the avoidable post-emission encode/copy/remap pass with a structured final-bytecode writer: emit feedback operands when completing each instruction, use actual output PCs for labels/source records, and retain a safe branch-width policy. Maintain a single registry, atom ownership, OOM cleanup and both interpreter encodings; never append slots independently in scattered peephole cases. Validate control-flow boundaries and identical semantic behavior. Then continue the pre-existing RayTrace empty-layout churn, keyed handlers, applicable store transitions and final whole-suite acceptance.

Evidence: [evidence/encoding-cost](evidence/encoding-cost). No baseline is promoted.

The later [final bytecode writer](BYTECODE-WRITER.md) removes the extra pass and supersedes this partial allocation repair. Its isolated measurements are recorded separately.
