# Current default: whole-program PGO on Octane

An [independent same-binary retest](../whole-program-pgo-retest-20261116/README.md)
is recorded separately: +2.86% plain / +2.05% cached, with no rebuild or profile
change. That report also separates throughput effects from latency variation
and explains the geometric-mean scoring comparison with the older 6% result.

Engine implementation ea369f4, both ordinary and single-top-cache modes.
Generated handlers O3, C translation units O2; the experimental group adds
standard LLVM instrumentation PGO to **both C and handlers**. LTO, compact-call
inlining and captured fusion remain off. No engine/workload change, static IR
branch hint, GC parameter override or instruction-set change is introduced.

## Preparation and correctness

Builds run in a private source snapshot. Its 228 tracked non-documentation
files match the current implementation; source hashes are retained. Each mode
gets independent off/train/use builds and a fresh profile. No old 96-handler
profile is reused. The current 250 handlers and their native/continuation
functions are covered by the generated-object audit.

Training runs the complete existing 21-file Octane bytecode corpus, plus small
JS differential/language/closure, raw-bytecode/call/ownership/interrupt and
qjsc/hello workloads. Standard llvm-profdata merges those successful profiles.
Bootstrap/compiler-generation profiles are excluded. Training and evaluation
use the same Octane corpus; no held-out workload result is claimed.

An initial auxiliary qjsc run failed because the frozen executable was moved
away from its build-local library. The corrected run invokes qjsc in the build
directory. All preparation was repeated in a fresh retry directory; no profile
from the failed attempt is merged. The initial failure remains separately
recorded, outside the successful commands and timed data.

Both off/use groups pass native raw 25,136, calls 210, ownership 421 and
interrupt 34 checks, plus captured/numeric/indexed/differential/cache/protocol/
frame/constructor JS suites and language/closure/loop/bigint/builtin/Intl tests.
Differential cases retain checksum 3225258874 across 16,399 cases. Training
native and differential checks pass too; qjsc/standalone hello returns 42 in
both train/use builds. These are directed correctness checks, not a full
Test262 result or a fix for the previously documented async-close and cached
destructuring integration failures. No new sanitizer result is claimed.

Profile-use builds complete with mismatched-CFG diagnostics treated as errors.
All 29 non-data-only C library objects have training counters, as do qjs.o,
qjsc.o and generated handlers. Pure data objects need no counters. Profile-use
library/entry objects and timed executables are counter-free. The used profile
SHA matches the manifest. Generated-function records are 668/668 ordinary and
928/928 cached; 472 and 665 have nonzero block-counter sums respectively.
These sums are not call counts or CPU-time shares. Root assembly native text
is unchanged, while C core and generated-handler text change. Native ABI/CFI
audits pass with zero normal BL calls and zero extra runtime calls.

## Complete scores

Sixteen valid full-suite processes: four rounds of four equal-length frozen
binary paths, alternating forward/reverse order. Each off/PGO pair runs twice
in each order. All 21 bytecodes load, zero external workload source files load;
dynamic eval/new Function inside a workload still compile normally. One runtime
serves the complete original suite. Formal version-9 scoring retains both
latency metrics. No compiler, correctness check or other benchmark runs during
the timing cohort. All binary/source/bytecode hash gates and wall/monotonic
clock checks pass. All valid samples remain, including low scores.

| Mode | Non-PGO rounds | PGO rounds | Non-PGO median | PGO median | Change |
| --- | --- | --- | ---: | ---: | ---: |
| Plain | 8097 / 8051 / 8094 / 7985 | 8135 / 8191 / 8263 / 8295 | 8072.5 | 8227 | +1.91% |
| Cached | 8626 / 8695 / 8580 / 8625 | 8886 / 8830 / 8805 / 8941 | 8625.5 | 8858 | +2.70% |

Paired changes are plain +0.47% / +1.74% / +2.09% / +3.88%, cached +3.01% /
+1.55% / +2.62% / +3.66%. All eight pairs are positive. Total CVs are plain
0.65% off / 0.88% PGO, cached 0.55% / 0.68%. This supports a modest local
benefit on the trained corpus, not a guaranteed gain on every workload.

The component results include opposing effects:

| Component | Plain | Cached |
| --- | ---: | ---: |
| EarleyBoyer | +11.18% | +11.46% |
| CodeLoad | +10.48% | +8.02% |
| PdfJS | +8.01% | +8.77% |
| RayTrace | +7.96% | +7.49% |
| NavierStokes | -8.62% | -4.93% |
| Box2D | -1.14% | -5.02% |
| Mandreel | -1.47% | -4.43% |

Full [component medians](cases.md), raw scores, CVs and paired changes are
retained. The two-group experiment does not isolate C PGO from handler PGO,
so its total gain must not be attributed solely to LLVM handler generation.
PGO remains an explicit build option; this measurement does not enable it in
the source default or replace the user's top-level binaries.

## Relation to the previous 8800-range default scores

The previous cached accepted default scored 8878 in its primary cohort, and
8830 in an independent confirmation. This cohort's non-PGO median is 8625.5,
2.84% below 8878. That cross-cohort decrease is real as an observation; it is
not the within-cohort PGO effect.

`baseline-identity.json` independently compares the rebuilt non-PGO runner
with the accepted historical runner: all non-debug executable/data sections,
sizes, addresses and symbols match exactly. The handler/core/root object text
also matches. Bytecode hashes are identical. File hashes differ because of
build/debug paths, not executable code or constants. There is no code/layout
change in this rebuilt default to explain a source-level regression.

Most cached throughput component medians also fall between cohorts, typically
about 1–4%; Splay is -6.25% and SplayLatency -19.80%. The current four baseline
samples have low within-cohort CV, which does not make cross-day environment
conditions identical. Both cohorts use AC power and report no thermal warning;
the current batch starts while charging, the earlier one fully charged. This
does not establish a causal effect of charging, CPU frequency, scheduling or
background activity. No hardware-event evidence isolates the exact cause.
Use paired same-cohort scores to estimate the PGO effect. A subsequent direct
old-binary/rebuilt-binary anchor control is retained separately below.

The direct anchor control runs the **actual historical 8878-median executable**
and this batch's rebuilt off executable, with equal-length paths, two forward/
reverse rounds and all full-suite/hash/clock validations. Old-binary SHA matches
the primary cohort's `repaired_tos` binary; rebuilt SHA matches this PGO cohort's
`tos_off` binary. All four samples are retained:

| Non-PGO cached executable | Round 1 | Round 2 | Median |
| --- | ---: | ---: | ---: |
| Historical frozen binary | 8699 | 8643 | 8671 |
| Rebuilt binary | 8695 | 8700 | 8697.5 |

Rebuilt/old paired changes are -0.05% / +0.66%; the median ratio is +0.31%.
Two rounds do not establish that small difference as a build gain. They do show
that the historical binary now also scores below 8800, and do not reproduce
a rebuilt-only roughly 3% regression. Together with exact runtime code/data
identity, this supports a cross-cohort runtime-condition/measurement shift,
without isolating its hardware or scheduling cause. [Anchor evidence](anchor/summary.json)
is separate from the sixteen-run PGO estimate and is not mixed into its medians.

## Evidence and reproduction

- `source-proof.json`: exact source projection, hashes, commit and scope.
- `prepare.py`: sequential Make off/train/use builds and independent profile
  training per mode; qjsc is invoked in its build directory.
- `commands.json`, `preparation-logs.tar.gz`: successful build/training/check
  commands and their complete stdout/stderr. Initial failed-attempt metadata is
  separate and is not included in the successful profile merge.
- `profile-use-proof.json`, `{plain,tos}/`: counter scope, profile hashes,
  changed C/handler text, unchanged root text, manifests and build flags.
- `measure.py`, `timed-binaries.json`, `metadata.json`, `timing-status.json`:
  frozen binary identities, order, clock/power/thermal observations and commands.
- `runs.json.gz`, `benchmark-logs.tar.gz`, `summary.json`, `results.json`:
  every valid formal result; no trimming by score.
- `archive.py`, `validation.json`: complete-round/source/binary/bytecode/profile
  checks before publishing evidence.

Build artifacts, profiles and binaries remain under
`.obj-octane-whole-pgo-20261116/retry/{plain,tos}`; PGO executables are
`{MODE}/bin/use-qjs` and `use-runner`. The frozen qjsc executable needs the
build-local library path to compile standalone programs, so use `source/qjsc`
while the matching phase/library is active rather than moving it in isolation.
Scripts record local snapshot/corpus paths; choose a fresh output directory
and source snapshot consistently when reproducing. Do not overwrite retained
results or mix profiles between modes/implementations.
