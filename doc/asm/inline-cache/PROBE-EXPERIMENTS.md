# Probe CFG experiments after stable initial layouts

Control: `09cf854`, frozen in `.obj-ic-initial`. The accepted pre-IC performance
baseline remains `68a1166`. These are isolated experiments, not a new whole-suite
acceptance result. All timing is non-PGO/non-LTO, serial, three rounds, without
overlapping builds or correctness suites.

## Rejected: share ordinary-hit completion

A single typed slot phi joined the primary, polymorphic, shared-primary and
shared-victim own-property hits before their load/store, refcount completion and
dispatch. The verifier checked every incoming store pointer. C runtime and
bytecode were unchanged. Both native modes passed directed initial-layout,
named/prototype/megamorphic, getter and ownership tests, plus 180 generator
checks. Machine audits reported zero normal calls. No full test262 or whole
Octane was run for this candidate.

The generated text shrank 59,680 → 58,752 bytes in plain and 84,764 → 82,920 in
TOS. For example, cached `get_field` shrank 856 → 644 bytes. This did not make
the experiment faster:

| Isolated suite | Plain change | TOS change |
|---|---:|---:|
| Gameboy | −0.61% | −2.39% |
| Typescript | −0.71% | −0.70% |

Fixed-work microtests with a fixed 268,435,456-iteration warmup also fail to
establish a benefit. Plain own-load time changes +0.27%, prototype +0.94%,
polymorphic +0.94%, mega +2.02%; TOS changes +1.06%, +3.93%, +3.31%, +3.67%.
Positive values here mean **more elapsed time**. The warmup is outside timing
and checks its result. The same 16,777,216 timed operations and checksums are
used in each variant.

The first attempt, with only a 4,096-iteration per-case warmup, had a first
control process much slower across several unrelated cases. It remains in
`micro-first/` and is not used to claim a speedup. The warmed rerun and all its
samples are retained separately. These measurements do not isolate a CPU-level
cause for every difference; neither code size nor guessed address placement is
used as a performance argument.

The source change, including its new pointer-phi verifier support, is reverted.
The original completion paths remain in production. Source snapshots, commands,
checks, sizes, audit summaries, binary hashes and every timing sample are in
[evidence/probe-shared](evidence/probe-shared).

## Rejected: unroll bounded polymorphic candidates

A separate candidate unrolled entries 1–3, preserving entry zero and the original
hit completions. An asserted shared limit kept the native bounds equal to the
C runtime's four-entry allocation. The verifier required initialized candidates,
polymorphic state, correct stride and correctly directed comparisons. It passed
181 generator checks and both native modes' initial-layout, named, prototype,
mega, getter and refcount smoke tests, with zero normal calls.

| Isolated suite | Plain change | TOS change |
|---|---:|---:|
| Gameboy | +0.20% | +0.78% |
| Typescript | +0.04% | −0.03% |
| RayTrace | +0.16% | −0.27% |

The same fixed-warmup microtest finds plain changes mostly within about 1%.
TOS own-read time changes −3.43%, but prototype +2.62%, TypedArray length
+4.92%, polymorphic +2.34% and mega +1.46%. The intended secondary-path gain
is not established. There is no full-suite result for this candidate. The small
isolated Gameboy gain does not justify the demonstrated tradeoffs, so its
runtime/codegen changes are also reverted. All samples and source snapshots are
in [evidence/probe-unroll](evidence/probe-unroll).

## Retained verifier correction

Inspection found that the shared guard verifier tested both operand orders even
for unsigned less-than. A reversed `vector_count < feedback_index` must not
prove `feedback_index < vector_count`. The retained change checks this inequality
in its original direction, with a mutation test. Equality/inequality guards
remain symmetric. The actual production generator already emits the correct
bound, so this is a compiler-verification repair, not a JavaScript runtime fix
or a performance claim. The production probe CFG and hit completions remain
those of `09cf854`. Regenerating both native modes after the verifier correction
passes 180 generator checks; actual `__text` bytes and all `qjs` symbol names and
addresses are identical to the frozen production objects. Machine audits still
report zero normal calls. See [evidence/probe-guard](evidence/probe-guard).

Prioritize required keyed execution and feedback addressing next, rather than
chasing small layout-sensitive changes to named probes. Keyed execution,
applicable store transitions and IC performance acceptance remain open.
