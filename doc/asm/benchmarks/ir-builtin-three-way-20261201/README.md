# Three-way non-PGO Octane comparison

Three serial rounds compare original C builtin bodies (a607480), dedicated-class index-table IR builtin dispatch (1b60508), and current direct-entry IR builtins with static slow targets (f735dff). Both ordinary and top-of-stack cached interpreters use C O2 and generated handlers O3, with PGO and LTO disabled. These are the frozen historical implementations, including their code-layout differences. No diagnostic padding is applied.

The starting variant rotates across the three rounds. The run was shortened from six rounds following the user request; the original plan and stopping details remain in metadata. Every fresh process loads the same 21 serialized bytecode files and runs the complete original Octane version 9 suite. All 18 runs passed; all samples are retained. Binary hashes match the prior archived measurements. The runner records source hashes for the checkout containing the runner; implementation revisions for each frozen binary are recorded separately in provenance.

## Total scores

| ABI | Implementation | Three scores | Geometric mean | CV |
|---|---|---|---:|---:|
| plain | c | 8259 / 8202 / 8235 | 8232.0 | 0.35% |
| plain | index | 8275 / 8236 / 8116 | 8208.7 | 1.01% |
| plain | direct | 8015 / 8316 / 8233 | 8187.0 | 1.90% |
| tos | c | 8905 / 8819 / 8817 | 8846.9 | 0.57% |
| tos | index | 8833 / 8906 / 8867 | 8868.6 | 0.41% |
| tos | direct | 8832 / 8878 / 8874 | 8861.3 | 0.29% |

## Paired comparisons

| ABI | Comparison | Total | Throughput only |
|---|---|---:|---:|
| plain | direct / c | -0.55% | -0.62% |
| plain | direct / index | -0.26% | -0.50% |
| plain | index / c | -0.28% | -0.11% |
| tos | direct / c | +0.16% | +0.21% |
| tos | direct / index | -0.08% | +0.37% |
| tos | index / c | +0.25% | -0.15% |

Changes are geometric means of within-round score ratios. Higher scores are better. The total is the original Octane score including latency components; throughput only averages the 15 throughput component ratios. The throughput diagnostic is not an alternative official Octane score.

## Component comparisons

| Component | Plain direct / C | Plain direct / index | Cached direct / C | Cached direct / index |
|---|---:|---:|---:|---:|
| Box2D | -10.93% | -10.72% | -2.55% | -4.35% |
| CodeLoad | +1.26% | +1.13% | +0.58% | +3.61% |
| Crypto | -0.05% | +0.53% | -0.58% | +3.14% |
| DeltaBlue | -0.92% | +1.07% | +2.28% | +0.78% |
| EarleyBoyer | -1.23% | -0.78% | -0.57% | +0.47% |
| Gameboy | +0.41% | +0.03% | -0.00% | -0.23% |
| Mandreel | +0.04% | -0.19% | +0.77% | +1.15% |
| MandreelLatency | +0.59% | -0.58% | +0.43% | +0.43% |
| NavierStokes | -0.50% | +0.05% | +0.21% | +0.93% |
| PdfJS | +2.75% | +1.21% | +1.73% | +1.14% |
| RayTrace | -2.19% | -2.30% | -0.65% | -0.08% |
| RegExp | +0.99% | +0.45% | -0.39% | -1.00% |
| Richards | -0.97% | +0.74% | -0.33% | -0.20% |
| Splay | +0.05% | +0.45% | -0.42% | -0.05% |
| SplayLatency | -0.64% | +3.62% | -0.87% | -7.07% |
| Typescript | +3.03% | +0.24% | +2.84% | -0.49% |
| zlib | -0.23% | +1.23% | +0.37% | +0.90% |

The complete raw per-run scores, execution order, input and binary hashes, power and thermal reports, historical implementation provenance, and all paired component ratios are in [measurements.json](measurements.json). This benchmark compares complete implementations and does not isolate builtin execution cost from changes to generic-call routing or machine-code placement.

## Interpretation

The current direct-entry implementation changes total scores by -0.55% ordinary and +0.16% cached versus the original C builtin bodies, and -0.26% ordinary and -0.08% cached versus index-table IR dispatch. This three-round cohort shows no clear overall Octane gain. Ordinary direct-entry scores span 8015 to 8316 (1.90% sample CV); small aggregate differences should not be treated as precise estimates of a stable speedup or slowdown. The specialized builtin microbenchmark gains from earlier reports do not translate into a clear complete-suite gain here. No microbenchmark reruns or PGO builds were part of this cohort.

## Comparison with the earlier direct-entry cohort

The six frozen executable hashes match their archived origins. The earlier four-round direct-versus-index cohort reported +0.54% ordinary and -0.51% cached; this three-round cohort reports -0.26% and -0.08%. The ordinary direct-entry Box2D scores here are 7283 / 10418 / 10388, versus C-body baseline 10328 / 10408 / 10378 and index-table baseline 10388 / 10348 / 10302. The first direct-entry Box2D sample is unusually low; its cause was not diagnosed, and it remains included. Ordinary total-score medians are C 8235, index 8236, direct 8233, illustrating the difference between a three-sample median and the geometric-mean aggregate when one run is low. These cohorts do not establish a stable sub-percent gain or loss.
