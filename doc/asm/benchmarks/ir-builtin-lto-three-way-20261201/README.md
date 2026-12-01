# Three-way full-LTO non-PGO Octane comparison

Three serial rounds compare original C builtin bodies (a607480), dedicated-class index-table IR builtin dispatch (1b60508), and current direct-entry IR builtins with static slow targets (f735dff). Both ordinary and top-of-stack cached interpreters preoptimize C at O2 and generated handlers at O3, then link their bitcode together with full LTO through clang -O2 -flto=full. PGO is disabled. The necessary assembly bridge remains native code. These are the frozen historical implementations, including their code-layout differences. No diagnostic padding is applied.

The starting variant rotates across the three rounds. Every fresh process loads the same 21 serialized bytecode files and runs the complete original Octane version 9 suite. All 18 runs passed; all samples are retained. Each final binary is frozen after the full-LTO ABI audit and correctness smoke checks. The runner records source hashes for the checkout containing the runner; implementation revisions for each frozen binary are recorded separately in provenance.

## Total scores

| ABI | Implementation | Three scores | Geometric mean | CV |
|---|---|---|---:|---:|
| plain | c | 8180 / 8225 / 8197 | 8200.6 | 0.28% |
| plain | index | 8188 / 8222 / 8208 | 8206.0 | 0.21% |
| plain | direct | 8260 / 8263 / 8150 | 8224.2 | 0.78% |
| tos | c | 8761 / 8843 / 8752 | 8785.2 | 0.57% |
| tos | index | 8820 / 8800 / 8801 | 8807.0 | 0.13% |
| tos | direct | 8815 / 8906 / 8813 | 8844.6 | 0.60% |

## Paired comparisons

| ABI | Comparison | Total | Throughput only |
|---|---|---:|---:|
| plain | direct / c | +0.29% | +0.40% |
| plain | direct / index | +0.22% | +0.34% |
| plain | index / c | +0.07% | +0.06% |
| tos | direct / c | +0.68% | +1.21% |
| tos | direct / index | +0.43% | +1.03% |
| tos | index / c | +0.25% | +0.18% |

Changes are geometric means of within-round score ratios. Higher scores are better. The total is the original Octane score including latency components; throughput only averages the 15 throughput component ratios. The throughput diagnostic is not an alternative official Octane score.

## Component comparisons

| Component | Plain direct / C | Plain direct / index | Cached direct / C | Cached direct / index |
|---|---:|---:|---:|---:|
| Box2D | +0.30% | +4.35% | +0.55% | +1.99% |
| CodeLoad | -0.30% | -0.94% | +0.62% | +0.21% |
| Crypto | -0.50% | -1.11% | +1.67% | -0.23% |
| DeltaBlue | +3.68% | +2.06% | +0.08% | +0.17% |
| EarleyBoyer | -0.34% | -1.10% | +0.34% | -0.44% |
| Gameboy | +0.38% | -0.16% | +1.24% | +0.63% |
| Mandreel | +0.23% | -0.42% | +0.28% | -0.29% |
| MandreelLatency | +0.19% | -0.19% | -0.84% | -0.85% |
| NavierStokes | -0.10% | -0.29% | +0.88% | -0.37% |
| PdfJS | +1.30% | +0.44% | +1.94% | +0.95% |
| RayTrace | -0.43% | +0.91% | +7.62% | +6.16% |
| RegExp | -0.42% | +0.20% | -2.03% | +5.92% |
| Richards | -0.63% | -0.75% | +0.55% | +0.31% |
| Splay | +0.26% | -0.26% | +0.72% | +0.02% |
| SplayLatency | -1.23% | -1.07% | -5.64% | -7.00% |
| Typescript | +3.01% | +2.35% | +3.33% | -0.27% |
| zlib | -0.33% | -0.04% | +0.70% | +0.95% |

The complete raw per-run scores, execution order, input and binary hashes, power and thermal reports, historical implementation provenance, and all paired component ratios are in [measurements.json](measurements.json). This benchmark compares complete implementations and does not isolate builtin execution cost from changes to generic-call routing or machine-code placement.

## LTO boundary and verification

All 31 C library translation units and the generated handler module are LLVM bitcode at the LTO input, for 32 bitcode members in each 33-member archive. The AArch64 assembly bridge is the remaining native member. The Octane loader is also compiled with full LTO. Every generated handler and continuation is listed in llvm.used so assembly-only entry references survive LTO. An initial link without this retention failed because continuation definitions disappeared; the same retention is applied to all six final builds. VM register assignments and continuation semantics are unchanged.

The linker saves its combined native LTO output. The existing inherited-root CFI normalization is applied to that object, and the machine-code section is verified unchanged by the metadata fix. The object is relinked with the original assembly bridge. Both the runner and correctness shell undergo the existing handler ABI audit; the audit wrapper additionally recognizes intervening C function boundaries in the mixed object. All six final runners report zero normal calls in handlers. All six configurations passed nine JS smoke suites covering builtin semantics, builtin calls and fallback, frame fallback, apply, code generation, cached properties, arithmetic, language, and closures. The correctness shell reuses the existing native REPL object; the timed Octane runner has no REPL dependency.

[proofs.json](proofs.json) contains all per-build input hashes, manifest hashes and summaries, final binary hashes, machine-code and CFI audits, correctness commands and outputs. [commands.json](commands.json) includes the build commands and initial unsuccessful link attempt. [build.py](build.py) and [finalize.py](finalize.py) reproduce the experiment from the frozen commits when called with implementation (`c`, `index`, `direct`) and ABI (`plain`, `tos`) arguments. These are experiment tools; the normal Makefile and engine sources are unchanged.

## Interpretation

Within the LTO cohort the current direct-entry implementation scores +0.29% ordinary and +0.68% cached against original C builtin bodies, and +0.22% ordinary and +0.43% cached against index-table dispatch. The 15 throughput components average +0.40% ordinary and +1.21% cached against the C builtin baseline. Three rounds show a small positive aggregate difference, not a demonstrated stable several-percent gain. SplayLatency remains variable, and individual total CVs range from 0.13% to 0.78%.

## Earlier non-LTO scores as a reference

These earlier measurements are from a different cohort. Their differences from the LTO scores must not be read as an isolated LTO effect. The earlier ordinary direct-entry cohort contained a low Box2D sample, while the LTO ordinary direct-entry Box2D scores are 10140 / 10140 / 10160.

| ABI | Implementation | Earlier non-LTO geometric mean | LTO geometric mean | Cross-cohort difference |
|---|---|---:|---:|---:|
| plain | c | 8232.0 | 8200.6 | -0.38% |
| plain | index | 8208.7 | 8206.0 | -0.03% |
| plain | direct | 8187.0 | 8224.2 | +0.45% |
| tos | c | 8846.9 | 8785.2 | -0.70% |
| tos | index | 8868.6 | 8807.0 | -0.69% |
| tos | direct | 8861.3 | 8844.6 | -0.19% |
