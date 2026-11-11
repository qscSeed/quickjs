# Repair measurement protocol

Accepted baselines are listed in ../../LAYERED_MIGRATION_BASELINES.md. Frozen
candidate snapshots and builds are held outside Git under .obj-layered; each
committed layer retains compiler/smoke logs and exact native-source, C-source
and binary hashes. Candidate builds were made with HEAD still at accepted189.
That field records build provenance, not a claim that every candidate is accepted.

Final whole-suite timing uses tools/bench-asm-codegen.py, the unchanged runner
and exactly the existing 21 serialized bytecode files. It compares original96,
accepted189 and repaired193/201/203/210/215 in both modes, two complete rounds
in reverse order. No builds/tests run concurrently. No user processes or power
settings are changed. Handler optimization is O3, C runtime O2, PGO/LTO/static
branch weights off. C source is checked byte-for-byte against e05db22 before
reusing its compiled objects. The per-layer source hashes distinguish candidates
which share the same build-time Git HEAD.

The reported medians and relative changes describe the retained samples. Two
rounds do not establish statistical significance for sub-percent differences.
A positive total does not excuse a repeated substantial per-suite regression;
comparison.json flags losses exceeding 2% in both matching rounds for review.
Isolated-suite diagnostics are explicitly marked: resetting cross-suite heap
history means their geometric means are not standard whole-run Octane scores.

interrupted-cohort retains the earlier long batch stopped for anchor drift.
original-isolated-cohort retains its complete 15-suite/17-result follow-up.
layer193 retains all failed pair/volatile/read-layout experiments and the
accepted lazy-index lowering checks. later-diagnostics retains focused later
layer repeats and the discarded 203 state-pair experiment. No rejected experiment
is included in final product source. The QoS wrapper was diagnostic only and
was never used for reported performance timing.

common96-vs-repaired215.json compares generated object-function bytes for all
96 ordinary/192 cache-plus-ordinary original functions. It includes exit bodies
and padding before final link relocation. Equal bodies do not prove equal final
addresses, cache/branch behavior, whole-interpreter code or performance.

Native runtime validation is on macOS AArch64. Instrumented ELF objects are
compile/audit checks only. A full Test262 or Linux runtime pass is not claimed.
