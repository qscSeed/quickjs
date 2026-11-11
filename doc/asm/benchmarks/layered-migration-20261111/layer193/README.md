# Binding layer repair

The original193 layer had repeated plain PdfJS/Mandreel/zlib losses of roughly
2–4% in the all-suite isolated diagnostic. The final repair keeps the same C
services, call count, bytecode format and ordinary/cached semantics.

- Bind closure indices directly in C argument register x1, eliminating the old
  x6-to-x1 bridge copy. Global-get/global-set continuations need no index save.
- Materialize an index from the immutable u16 operand at PC-2 only in blocks
  which actually call another binding service. Ordinary cell assignment does
  not spill or reload an unused index after metadata lookup. The audit permits
  only this declared offset, and an actual object-mutation test rejects PC-4.
  The old handwritten implementation already used PC-2 after C calls.
- Classify reference tags before the scalar TDZ marker. LLVM can then remove
  the redundant TDZ check on references and the redundant retain check on
  scalars, and naturally forms LDP. There is no new inline LDP or volatile load
  in this getter repair. A native check verifies paired reads before reference
  classification in both storage modes.

Every candidate/failed experiment is retained. Volatile aggregate and forced
pair-capture experiments did not repair Mandreel/zlib and were discarded.
The direct bridge/reference CFG removed most loss; an eager index reload still
left plain Mandreel -1.17% and zlib -0.79% over four paired rounds. Moving that
reload to the paths which actually use it gave Mandreel -0.44%,
MandreelLatency +1.32% and zlib -0.15% over two paired rounds. All are
**isolated-suite diagnostics**, not standard full-run Octane scores.

The final source passes 88 compiler/native checks, including instrumented ELF
builds. Both native modes pass 13,644 raw-bytecode checks, 16,399 differential
cases (checksum 3225258874), 210 JS-call checks with zero ordinary-bytecode C
fallback, and the directed bindings/cache/numeric smoke. Proof/source/binary
hashes are in proof.json. Whole-run acceptance evidence is recorded separately
in the shared repaired-cohort timing directory and baseline ledger.
