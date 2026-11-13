# Accumulated port: complete non-PGO validation cohort

Frozen implementation 1d873d3, repository HEAD a32bafa. Compare accepted
pre-port c692549, repaired pre-fusion 5e8254f and current captured composition.
Plain machine code equals the repaired predecessor, so that control is only
timed in cached mode. C O2, handlers O3, PGO/LTO and compact-call inlining off.
GC metadata/list-transfer candidates are not included. This is the complete
cohort before the subsequent fusion-miss investigation, not a claim that the
last fusion increment is an accepted performance improvement.

Fifteen valid full-suite processes: five variants, three alternating rounds,
equal-length frozen binary paths. Each loads the same 21 offline bytecodes,
uses one runtime for the complete original suite and retains both latency
scores in the official version-9 total. No GC threshold, warmup, adaptive work
or score is changed. No compilation, correctness check or other benchmark
runs concurrently. All source/binary/bytecode hash gates and wall/monotonic
clock checks pass. No samples are excluded.

| Mode / stage | Round 1 | Round 2 | Round 3 | Median | CV |
| --- | ---: | ---: | ---: | ---: | ---: |
| Plain pre-port | 8311 | 7917 | 7990 | 7990 | 2.60% |
| Plain current | 8324 | 8272 | 8206 | 8272 | 0.72% |
| Cached pre-port | 8657 | 8631 | 8557 | 8631 | 0.60% |
| Cached repaired, before fusion | 8878 | 8818 | 8908 | 8878 | 0.52% |
| Cached current | 8934 | 8917 | 8868 | 8917 | 0.38% |

Current/pre-port median ratios are plain **+3.53%**, cached **+3.31%**.
Paired changes are plain +0.16% / +4.48% / +2.70%, cached +3.20% / +3.31% /
+3.63%. This establishes the observed result of this cohort; three rounds
are not a universal speedup guarantee. Complete [case medians](cases.md), CVs,
paired changes, raw payloads and stdout remain archived. The original C-only
interpreter is not a timed variant here. The earlier inline-call experiment
is not enabled or being scored by this table.

The previous Crypto and Box2D losses are restored: relative to pre-port,
cached Crypto is -0.17% and plain Box2D -0.48%; neither has three negative
paired directions. The repairs' more specific before/after evidence remains
in [the repair cohort](../mainline-ir-repair-20261114/README.md).

The final fusion increment needs further work despite a +0.44% cached total
median: its paired total changes are +0.63% / +1.12% / -0.45%. Relative to
repaired cached, zlib is -2.59% (all three pairs negative, CV 0.61% / 0.13%),
and NavierStokes is -1.07% (all pairs negative, CV 0.26% / 0.29%). Preserve
these observations as regression evidence rather than explaining them away
with total-score variation. The speculative entry adds tag/opcode checks and
a fallback branch even when the bytecodes do not match; subsequent focused
controls test whether reducing that miss path helps. This cohort alone does
not assign an instruction-level cause or accept the fusion increment.

`archive.py` refuses incomplete cohorts, invalid clock records, missing rounds,
changed engine sources, changed binaries or changed bytecodes. Exact commands,
implementation provenance and hashes are in proof.json, metadata.json and
timing-status.json. Correctness evidence is the preceding [captured composition
checkpoint](../mainline-ir-captured-20261114/README.md), including its known
pre-existing integration-test limitations.
