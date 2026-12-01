# Complete Octane after builtin semantic migration

Three serial rounds compare original C builtin bodies (a607480), the prior direct-entry IR builtins (f735dff), and the current semantic IR implementation (faa2a2e). Both ordinary and top-of-stack cached interpreters use C O2 and generated handlers O3, with PGO and LTO disabled. These are the frozen historical implementations, including their code-layout differences. No diagnostic padding is applied.

The starting variant rotates across the three rounds. Every fresh process loads the same 21 serialized bytecode files and runs the complete original Octane version 9 suite. All 18 runs passed; all samples are retained. The two frozen baseline variants per ABI match their prior archived hashes, and current binaries match the implementation used in the recorded fixed-work and correctness checks. The runner records source hashes for the checkout containing the runner; implementation revisions for each frozen binary are recorded separately in provenance.

## Total scores

| ABI | Implementation | Three scores | Geometric mean | CV |
|---|---|---|---:|---:|
| plain | c | 8296 / 8310 / 8197 | 8267.5 | 0.75% |
| plain | before | 8122 / 8213 / 8348 | 8227.1 | 1.38% |
| plain | current | 8229 / 8252 / 8242 | 8241.0 | 0.14% |
| tos | c | 8779 / 8898 / 8799 | 8825.2 | 0.72% |
| tos | before | 8949 / 8859 / 8944 | 8917.2 | 0.57% |
| tos | current | 8950 / 8949 / 8947 | 8948.7 | 0.02% |

## Paired comparisons

| ABI | Comparison | Total | Throughput only |
|---|---|---:|---:|
| plain | current / c | -0.32% | -0.09% |
| plain | current / before | +0.17% | -0.04% |
| plain | before / c | -0.49% | -0.05% |
| tos | current / c | +1.40% | +0.51% |
| tos | current / before | +0.35% | -0.03% |
| tos | before / c | +1.04% | +0.54% |

Changes are geometric means of within-round score ratios. Higher scores are better. The total is the original Octane score including latency components; throughput only averages the 15 throughput component ratios. The throughput diagnostic is not an alternative official Octane score.

## Component comparisons

| Component | Plain current / C | Plain current / before | Cached current / C | Cached current / before |
|---|---:|---:|---:|---:|
| Box2D | +0.22% | +4.80% | +0.91% | -0.00% |
| CodeLoad | -1.18% | -2.70% | -0.88% | -1.97% |
| Crypto | -0.39% | -0.15% | -0.98% | -1.46% |
| DeltaBlue | -0.40% | -1.33% | +0.50% | -0.28% |
| EarleyBoyer | -1.63% | -0.65% | -0.02% | +1.33% |
| Gameboy | +0.56% | +0.03% | +0.32% | +0.29% |
| Mandreel | +0.48% | +0.08% | +0.09% | -1.17% |
| MandreelLatency | -0.00% | -0.20% | -0.00% | -0.22% |
| NavierStokes | +0.94% | +1.14% | +0.63% | -0.18% |
| PdfJS | +1.75% | -0.54% | +1.70% | -0.43% |
| RayTrace | -1.19% | -1.09% | -0.48% | -0.30% |
| RegExp | -0.18% | -0.43% | +0.96% | +0.45% |
| Richards | +0.00% | +0.55% | +0.09% | +0.48% |
| Splay | -0.98% | -0.49% | +0.39% | +0.37% |
| SplayLatency | -4.05% | +3.71% | +17.27% | +6.90% |
| Typescript | +2.20% | -0.58% | +3.33% | +0.35% |
| zlib | -1.47% | +0.94% | +1.19% | +2.19% |

The complete raw per-run scores, execution order, input and binary hashes, power and thermal reports, historical implementation provenance, and all paired component ratios are in [measurements.json](measurements.json). This benchmark compares complete implementations and does not isolate builtin execution cost from changes to generic-call routing or machine-code placement.

## Interpretation

The current implementation's total score changes by +0.17% ordinary and +0.35% cached against the previous direct-entry implementation. Across the 15 throughput components the changes are -0.04% and -0.03%. Thus this cohort shows essentially unchanged full-suite throughput; the local improvements measured in the preceding fixed-work report do not establish an overall Octane speedup. SplayLatency (+3.71% ordinary, +6.90% cached) is the main positive contribution to the total-score difference, with a slight negative contribution from MandreelLatency. The ordinary Box2D component is also variable.

Against the original C builtin baseline, current total changes are -0.32% ordinary and +1.40% cached; throughput changes are -0.09% and +0.51%. The cached total difference includes a +17.27% SplayLatency change. C here means only the four builtin bodies; all three implementations use the generated-handler AArch64 interpreter.

CodeLoad scores decline -2.70% ordinary and -1.97% cached relative to the previous direct-entry implementation. This measured component difference is retained; the suite does not identify whether builtin behavior, generic-call routing, code placement or external variability is responsible. No root-cause attribution is made here. Only three rounds were requested, so small aggregate changes are not claimed as stable effects.

## Focused raw component scores

| ABI | Component | Prior direct scores | Current scores | Within-round changes |
|---|---|---|---|---|
| plain | CodeLoad | 45142 / 44877 / 44447 | 43049 / 43391 / 44405 | -4.64% / -3.31% / -0.09% |
| plain | Box2D | 8632 / 10338 / 10408 | 10398 / 10428 / 9859 | +20.46% / +0.87% / -5.27% |
| plain | SplayLatency | 22900 / 24175 / 30372 | 25857 / 27977 / 25928 | +12.91% / +15.73% / -14.63% |
| tos | CodeLoad | 43788 / 45040 / 43990 | 43078 / 43485 / 43624 | -1.62% / -3.45% / -0.83% |
| tos | Box2D | 11952 / 11940 / 11649 | 11869 / 11787 / 11881 | -0.69% / -1.28% / +1.99% |
| tos | SplayLatency | 29690 / 23801 / 30348 | 29755 / 30308 / 29048 | +0.22% / +27.34% / -4.28% |

All 18 raw logs are archived. No engine source or compiler option changed during this timing cohort. The final executable and bytecode hashes were verified again after measurement.
