# Call-path diagnosis: candidates rejected

Active source remains c692549 (parent passed to native frame initialization).
None of the frame-pool, compact metadata, call-result cache, or 64-byte cleanup
alignment candidates is adopted. Frozen patches and all timing samples are kept
for further analysis; no overall performance baseline is advanced.

## What is established

The original residual was cached `call0` time, about +5.51% versus the old
x27-state artifact. This is a fixed-work JavaScript-call microbenchmark, not a
5.51% whole-engine score decline. The earlier full Octane comparison showed a
cached overall median -0.72%, including Box2D -5.95% and Richards -1.81%.

A concrete removable cost exists at successful invocation completion: after
releasing caller operands, the continuation stores the result pair to the VM
stack and uses ordinary dispatch. The result-cache candidate instead shares
property-result publication, passes x0/x1 and selects cached dispatch. It adds
no C calls or frame fields. Ordinary-mode handler text is byte-identical to
c692549. Both modes pass 138 compiler/object/CFI tests and raw/call/differential/
ownership/reentry/language smokes; see ../cached-result-micro/build-proof.json,
extra-tests.json, compiler-tests.txt and machine-evidence.json.

Saving this store is not by itself a sufficient performance repair. In an
isolated seven-round comparison against c692549, cached missing-argument calls
regress substantially. Thus the optimization is rejected, despite benefiting
call0. Instruction-level attribution of the missing-argument slowdown is still
open. Code placement and different frame initialization/cleanup work are
hypotheses; neither is established as the hardware cause.

## Isolated result-cache validation

Seven alternating serial rounds, 50M iterations, frozen cached binaries.
`parent_tos` = c692549 `.obj-entry-frame/parent-final/tos/qjs`;
`result_tos` = candidate `.obj-entry-frame/cached-result/tos/qjs`.
All checksums match. No samples excluded. Times are medians in milliseconds.
Paths differ in length; this is a limitation of this series. Earlier equal-path
experiments are retained separately, rather than mixed into these medians.

| Case | Parent | Result cache | Time change |
| --- | ---: | ---: | ---: |
| call0 | 587 | 562 | -4.26% |
| call1 | 690 | 686 | -0.58% |
| missing | 916 | 994 | +8.52% |

The separate five-round three-baseline series in ../cached-result-micro also
shows cached missing +8.66% versus 7f9a675; it cannot be dismissed as a single
outlier. These observations justify rejecting the candidate, not claiming the
old call0 residual fully fixed.

Focused Octane: five alternating rounds per suite, both cached binaries above
using their matching frozen runners, all 21 qbc files loaded and no source files.
Scores are medians; higher is better. Every run is valid, zero exit status.

| Suite | Parent | Result cache | Score change |
| --- | ---: | ---: | ---: |
| Richards | 2451 | 2478 | +1.10% |
| Box2D | 11905 | 11940 | +0.29% |

Box2D is essentially flat in this series. These two suites do not substitute for
a full Octane run or override the missing-argument regression.

## Rejected alignment follow-up

The short alignment screen suggested a 64-byte native-cleanup entry alignment
might improve missing calls. Longer tests did not support adopting it.
In the initial three-round focused comparison (before = 7f9a675, candidate =
parent parameter + result cache + alignment), cached Richards rose 1.21%
(2397 -> 2426), but cached Box2D fell 4.07% (11834 -> 11352), all three pairs
negative for Box2D. Plain Richards/Box2D changed +1.41%/+0.94%.

A separate three-round cached Box2D isolation compares unaligned result cache
with aligned result cache: 11846 -> 11427, -3.54%. The aligned candidate loses
in all three pairs. The old before_tos control in that series has 6.19% CV;
its median is not suitable for cross-series improvement claims. Reject the
alignment setting; its patch is in ../cached-result-final-micro/candidate.patch.

## Reproduction and evidence

C O2, handlers O3, no PGO/LTO. Each process uses the existing bytecode runner.
No compiler/correctness workload ran during timings. Frozen binary and 21 qbc
hashes were validated. Unbuilt alignment source was reverted while the
result-only frozen binaries were being timed; it did not change those binaries.

* Richards/, Box2D/: initial three-round before/plain/cached alignment cohort.
* Box2D-isolate/: three cached variants, three rounds.
* Richards-result-only/, Box2D-result-only/: parent vs unaligned result cache,
  five rounds.
* parent-micro/: seven-round isolated microbenchmark, all raw samples/logs.
* Each series retains metadata, runs, summary and compressed original logs.
* ../frame-pool-micro, ../compact-return-micro, ../aligned-return-micro:
  rejected frame-layout candidates, patches and correctness/performance proof.
* ../cached-result-micro: unaligned candidate patch, build/correctness and first
  five-round micro cohort.
* ../cached-result-final-micro and ../alignment-screen: rejected alignment
  candidate, screen and longer equal-path micro cohort.

To rerun focused Octane, use tools/bench-asm-codegen.py with --suite Richards
or --suite Box2D, --rounds 5 --order alternate and the frozen parent/result
runners named above. To rerun micros, use
../register-state-20261112/call-micro.py (relative to entry-frame-20261113's
parent directory) with --case call0 --case call1 --case missing --rounds 7
--iterations 50000000 and those frozen qjs binaries. Results directories must
be new. No source/GC-threshold/runtime-policy change is part of these candidates.
