# Independent complete Octane PGO retest

This repeats the preceding [whole-program PGO comparison](../whole-program-pgo-20261116/README.md)
without rebuilding, retraining or changing the executable paths. Every frozen
binary SHA-256 and path matches the preceding cohort exactly. The 21 bytecode
hashes and comparison/runner sources also match. Current implementation remains
ea369f4; the intervening eb4a9e5 commit only records the earlier measurements.

Handlers O3, C O2, whole-program C plus handler PGO; LTO, compact-call inlining,
captured fusion and static IR branch hints remain off. Training/correctness,
counter-removal and ABI/CFI evidence is linked from the preceding report. No
new correctness or profile-training result is implied by this timing-only
repeat. Runtime GC parameters and the original benchmark are unchanged.

Four alternating forward/reverse rounds, sixteen valid full-suite processes.
Each pair runs twice in each order. One runtime per complete original suite;
all 21 offline bytecodes load, while dynamic eval remains part of workload
execution. Formal version-9 scoring keeps both latency metrics. All executable,
source, bytecode and wall/monotonic clock gates pass. No compiler/correctness
jobs run concurrently. No valid sample is trimmed or excluded.

## Results

| Mode | Non-PGO rounds | PGO rounds | Non-PGO median | PGO median | Change |
| --- | --- | --- | ---: | ---: | ---: |
| Plain | 8104 / 8079 / 8051 / 8054 | 8380 / 8288 / 8307 / 8268 | 8066.5 | 8297.5 | +2.86% |
| Cached | 8627 / 8633 / 8697 / 8648 | 8808 / 8820 / 8816 / 8951 | 8640.5 | 8818 | +2.05% |

Paired changes are plain +3.41% / +2.59% / +3.18% / +2.66%, cached +2.10% /
+2.17% / +1.37% / +3.50%. All eight pairs are positive. Total CV is plain
0.31% off / 0.59% PGO, cached 0.37% / 0.77%. These are modest gains on the
Octane training corpus, not a universal workload guarantee.

| Mode | Earlier PGO change | Retest PGO change |
| --- | ---: | ---: |
| Plain | +1.91% | +2.86% |
| Cached | +2.70% | +2.05% |

The non-PGO medians move only -0.07% plain / +0.17% cached between these two
cohorts. PGO medians move +0.86% plain / -0.45% cached. The latest cached
baseline remains around 8640, not the historical 8878. The preceding report's
direct old-binary anchor and exact non-debug code/data identity show that the
historical binary itself also scores around 8600–8700 in the current session.
The exact system-level cause of the historical shift is not isolated.

Component gains and regressions persist. In this retest, cached EarleyBoyer
is +11.96%, CodeLoad +8.78%, PdfJS +8.87%, while Box2D is -4.21%, NavierStokes
-4.65%, Mandreel -4.32% and MandreelLatency -4.93%. Plain NavierStokes is
-8.22%. Full [case medians](cases.md), distributions and CVs remain available;
the positive total does not imply an all-component win.

## Does nonlinear scoring explain 6% becoming 2%?

Octane's seventeen reported component scores, including two latency scores,
are geometrically averaged. For one paired run, its total-score ratio is:

```text
PGO_total / off_total = (product(component_PGO / component_off))^(1/17)
```

Displayed component scores are rounded, so reconstructing from those printed
values has small rounding error. If every component improves 6%, the total
also improves 6%, regardless of its initial absolute score. There is no
high-score saturation that turns the same uniform 6% gain into 2%. A single
component improving 10%, with the other sixteen unchanged, raises the total
only about 0.56%. Gains and losses combine in log space.

The older roughly 6% result is a different engine checkpoint: 96 generated
operation descriptions versus the current 250 runtime handlers and refactored
frame/data paths. The old/current bytecode, runner and comparison-driver
SHA-256 values match, so this is not a changed corpus or scoring formula.
The observed component effects themselves differ: for example, old cached
Crypto is +8.89% versus +1.52% in the initial current cohort and +3.82% in this
retest; old CodeLoad +12.95% versus +8.02% / +8.78%. Old cached NavierStokes
is -1.99% versus -4.93% / -4.65%. Uniform-gain compression does not explain that.

Latency variation also shifts the reported total between two measurements of
the **same binaries**: cached SplayLatency median changes from +15.84% in the
initial current cohort to -2.08% in this retest. Plain changes from -3.58% to
+9.99%. Comparing ratios of component medians is descriptive; their geometric
mean need not equal the ratio of the two total-score medians.

An additional diagnostic uses only the fifteen throughput components: within
each paired round, geometrically average their PGO/off ratios, then average
those four ratios geometrically. Both latency components are omitted **only
from this diagnostic**; official totals and all samples above remain intact.

| Engine / cohort | Plain throughput-only diagnostic | Cached throughput-only diagnostic |
| --- | ---: | ---: |
| Historical 96-description checkpoint | +1.03% | +5.58% |
| Current initial cohort | +2.68% | +2.56% |
| Current retest, identical binaries/profile | +2.97% | +2.80% |

Thus cached incremental benefit is smaller even with the same throughput-only
statistic, while ordinary-mode benefit is higher than the historical result.
The behavior is not a uniform progressive loss of PGO effectiveness. Fewer
remaining optimization opportunities after improving the non-PGO paths is a
possible explanation, but no matched old/new ablation establishes that cause.
This comparison does not isolate C PGO from handler PGO or identify a specific
LLVM transformation responsible for the case regressions. No such causal
claim is made from scores or counter sums alone.

## Evidence

`metadata.json`, `timed-binaries.json` and `proof.json` pin the unchanged inputs.
`timing-status.json`, `measure.py` and `validation.json` retain the execution
order and clock/hash gates. `runs.json.gz` and `logs.tar.gz` retain all sixteen
raw processes. `summary.json`, `results.json`, `previous-comparison.json` and
`aggregation-analysis.json` contain the untrimmed values and explicitly labelled
derived diagnostics. `archive.py` refuses partial cohorts, changed binaries,
changed executable paths, changed bytecodes or changed engine sources.

All results remain separate from the preceding cohort. No old high score is
substituted for a new baseline, and the throughput-only diagnostic does not
replace the official complete-suite score.
