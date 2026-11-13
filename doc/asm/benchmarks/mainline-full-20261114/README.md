# Accumulated mainline port: full non-PGO checkpoint and regression isolation

This is the complete b103259 checkpoint, before the subsequent repairs.
Compare the frozen accepted pre-port default, c318163 runtime-only port and
b103259 runtime plus prototype/double-pair/TypedArray IR batch. C O2,
handlers O3; no PGO/LTO; compact-call inlining off. Both modes use the same
21 offline bytecodes, one runtime for the whole original suite, unchanged
warmup/adaptive work, thresholds and official version-9 scoring.

Three alternating rounds, six variants, 18 valid processes. All binary and
bytecode hash gates and wall/monotonic clock checks pass; no sample is
excluded. Equal-length frozen executable paths and exact commands/hashes
are retained in full/proof.json and full/octane/metadata.json. Compilation
and correctness checks finish before timing.

| Mode | Pre-port rounds (median) | Runtime rounds (median) | Current rounds (median) | Current / pre-port | Current / runtime |
| --- | --- | --- | --- | ---: | ---: |
| Plain | 8087 / 7726 / 7708 (7726) | 8196 / 7877 / 7782 (7877) | 8118 / 8145 / 7931 (8118) | +5.07% | +3.06% |
| Cached | 8517 / 8543 / 8313 (8517) | 8753 / 4660 / 8414 (8414) | 8681 / 8755 / 8445 (8681) | +1.93% | +3.17% |

The runtime-cache 4660 row passes validation and is **retained**. Multiple
middle workloads drop in that row; neither source nor captured evidence
establishes its cause. The runtime-cache total CV is 31.22%, versus 1.88%
for current and 1.49% for pre-port. Plain total CVs are 2.73%, 2.73%, 1.45%.
Do not claim a repeatable 3% incremental IR gain from these median ratios.

Current/pre-port paired total changes are plain +0.38% / +5.42% / +2.89%,
cached +1.93% / +2.48% / +1.59%. Current/runtime pairs are plain -0.95% /
+3.40% / +1.91%, cached -0.82% / +87.88% / +0.37%. Full case medians are in
cases.md; raw payloads and all stdout are archived alongside summaries.

Two regressions require repair despite positive total medians: cached
Crypto current/runtime -8.79% (all three paired directions negative), and
plain Box2D -5.82%. A predeclared six-round focused cohort compares the
runtime-only, prototype-only, prototype+double-pair and typed-store stages.
Both focused cohorts pass all 48 workload/hash/clock validations, serially
without compilers or correctness jobs. Each still loads all 21 bytecodes,
but runs only its named suite: these are diagnostics, not overall scores.

| Focused metric | Runtime | Prototype | + double-pair | + typed store |
| --- | ---: | ---: | ---: | ---: |
| Cached Crypto | 3543 | 3522.5 | 3150.5 | 3386.5 |
| Plain Box2D | 10353 | 9892 | 9864 | 9840.5 |

The double-pair batch establishes a cached Crypto regression (about -11.08%
versus runtime), while prototype alone is -0.58%. The prototype batch
establishes the plain Box2D regression (-4.45%). Typed-store insertion changes
Crypto's magnitude, so code placement can matter as well as branch structure;
these rows do not assign a fraction of the loss to a single instruction.

Actual emitted code shows two concrete changes to investigate: explicit
double-pair specialization makes the integer add path a taken CBZ rather
than fallthrough; sharing String entry with the object lookup lets LLVM put
String tag classification before the ordinary object test and loses the
local object-only release fact. The repairs withdraw the redundant extra
double-pair graph and put primitive lookup in a cold IR continuation, with
both modes still using one lookup description. No static branch weights,
per-bytecode C calls or GC parameter workaround is introduced. This cohort
is a diagnostic checkpoint; performance-baseline acceptance awaits repairs.
