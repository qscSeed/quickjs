# Opt-in compact-call inlining: complete comparison batch (2026-11-14)

Requested suites: both Octane and JetStream. Compare the accepted default
c692549 runtime implementation with the experimental `ASM_INLINE_CALLS=y`
implementation 56ba9f6 (repository HEAD a4a38fe when frozen). Both plain and
TOS-cache modes are measured. The proposed shared ordinary/cached entry body
has **not** been implemented in these artifacts. No engine changes are made
for this batch. Handlers O3, C O2, PGO/LTO off. Source and binary hashes are
retained in build-proof.json and each suite's metadata.

Four variants use equal-length frozen executable paths. Reuse the previous
frozen default libraries and the fully evaluated opt-in libraries; the earlier
[identity proof](../inline-call-20261113/opt-in-identity.json) confirms default
machine text equals the accepted baseline and enabled text equals the original
measured inlining candidate. JetStream adapters are freshly linked from the
same tools/jetstream-shell.c against those libraries. Full commands and hashes
are retained. No comparison against the original C interpreter is implied by
the benchmark tables.

## Correctness before timing

All 143 compiler/build/layout/object checks pass. Both experimental modes run
27 JavaScript files (12 upstream/module/example files and 15 ASM-specific
files), four native C test executables and the assembly/object coverage audit.
This is 54 JS file executions and eight C fixture executions, plus two audits.
The build/helper commands are separately recorded in correctness.json.

Raw bytecode: 14,292 checks per mode; native calls: 210 checks with zero
ordinary/base-constructor C fallbacks; focused compact-call/frame-shape tests:
3,808; differential cases: 16,399 (checksum 3225258874); ownership: 421;
interrupt/reentry/stack limits: 34. Other ASM checks retain their full outputs.
Worker and dynamically loaded bjson/Point C-module tests are included.

The full integration file is **not entirely passing**:

- Plain/default and plain/inline both fail the existing async iterator close
  assertion in `test_for_await`: `next,close-start,after` versus expected
  `next,close-start,close-end,after`. Original C e05db22 reproduces it too.
- Cached/default and cached/inline both fail the existing destructuring/spread
  case with `TypeError: not an object`. The full file stops there, before the
  async close test.
- All 15 integration subtests are additionally run in isolated processes on
  five engines: both default/inline modes and original C. All return codes,
  stdout and stderr match between each experimental mode and its default.
  Isolated cached modes also expose the async close failure. No new failure
  specific to compact-call inlining is observed. The original test source is
  unchanged; the diagnostic copy only selects one named test per process.

The first Intl run failed a date assertion under the local timezone; the
unchanged default also fails it. With TZ=UTC, both experimental modes pass
Intl. Preserve the initial failure and run the complete cohort under UTC;
no test assertion or implementation is patched. The isolated original-C qjs
links the previously verified C-only library; it is a correctness diagnostic,
not a timed benchmark variant.

## Timing protocol

Compilation and correctness checks finish before timing. Octane and JetStream
run **serially**. A process-lifetime `caffeinate -i` assertion prevents idle
sleep. The orchestrator monitors wall-minus-monotonic clock bias at 1 Hz: any
jump larger than one second stops and invalidates the entire active cohort,
retains it with INVALID.json, and restarts in a fresh output directory. Whole
cohorts, never selected slow samples, are excluded for clock discontinuity.

Octane: existing 21 offline bytecode files; three full runs per variant,
alternating forward/reverse order. Both latency metrics remain in the official
Score (version 9) total. Validations and per-variant CV are retained.

JetStream: the same frozen JetStream 2.2 release and predeclared 54-workload
JavaScript subset used in the previous [JetStream comparison](../jetstream-20261113/README.md).
Eight iterations per fresh workload process, three processes per variant;
648 measured processes if the cohort completes without interruption. The
upstream workloads, built-in validation and scoring are unchanged. Source
compilation remains included. Wasm/Worker plans are unavailable in this shell;
Basic/WSL/OfflineAssembler remain excluded for the previously documented
compatibility/probe-limit reasons. This is an abbreviated JS-subset comparison,
**not an official complete JetStream score**. The aggregate is the geometric
mean of the 54 per-workload score medians.

Do not compare absolute scores to the 11/13 cohort: all conclusions use
same-cohort default/experimental ratios. The complete results are below.

## Complete results

All 12 Octane runs and 648 JetStream workload processes are valid. Both accepted timing cohorts pass the wall/monotonic clock monitor. All workload validations and final source/binary hash gates pass.

| Suite | Mode | Default | Inline | Change |
| --- | --- | ---: | ---: | ---: |
| Octane | plain | 7963.000000 | 7836.000000 | -1.59% |
| Octane | tos | 8418.000000 | 8369.000000 | -0.58% |
| JetStream JS subset | plain | 45.029029 | 45.039196 | +0.02% |
| JetStream JS subset | tos | 47.518438 | 47.933020 | +0.87% |

Octane complete totals and paired rounds (score higher is better):

| Mode | Default rounds | Inline rounds | Paired changes | CV default / inline |
| --- | --- | --- | --- | --- |
| plain | 7886 / 7963 / 8023 | 7836 / 7606 / 8003 | -0.63% / -4.48% / -0.25% | 0.86% / 2.55% |
| tos | 8418 / 8200 / 8423 | 8459 / 8369 / 8336 | +0.49% / +2.06% / -1.03% | 1.53% / 0.76% |

JetStream paired synthetic-round geometric-mean changes (each round uses
the same 54 workloads; the primary aggregate above uses case medians):

- plain: +0.05% / +0.10% / -3.17%.
- tos: -0.76% / +3.72% / +0.32%.

Per-case medians and CV are in [JetStream cases](jetstream/cases.md) and
[Octane cases](octane/cases.md). All successful samples are retained; no
score-based trimming or exclusions are applied. Source/binary hashes are
in each metadata file and build-proof.json. The raw run payloads and stdout
are compressed without content changes.

## Interpretation

There is no consistent overall speedup across the two suites. Keep the option
default-off; this batch makes no implementation or performance-baseline change.
Octane plain is lower in all three paired rounds, with a wide magnitude range;
cached round directions are mixed. JetStream plain is essentially unchanged,
and cached's +0.87% primary aggregate is smaller than its synthetic-round
spread (-0.76% / +3.72% / +0.32%). These three abbreviated rounds do not prove
a repeatable cached-wide improvement.

Large per-case changes and CV matter. JetStream cached PdfJS median is -18.73%
(CV default 1.54%, inline 13.07%), and UniPoker is -13.92% (1.32% / 10.23%).
The largest apparent cached gain is base64-SP +48.47%, with high CV
(27.89% / 11.06%). Retain all these samples: do not treat the positive outlier
as established benefit or dismiss the negative medians as pure noise. The
common aggregation can conceal opposing case-level effects. This benchmark
batch does not isolate their instruction-level causes.

The original-C and existing-default integration failures remain unfixed and
are not attributed to inlining. No new mismatch is observed in the tested
experimental/default correctness pairs. This is the checked local suite,
not a complete Test262 conformance run.
