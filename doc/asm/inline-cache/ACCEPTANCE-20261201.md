# Full Octane and upstream test262 comparison

The completed named-IC checkpoint `cc50979` (documentation head `d65c164`) is compared with the accepted pre-IC baseline `68a1166`. **Performance acceptance fails: the current IC is slower in both modes.** The accepted baseline is not advanced. This is a verification checkpoint for the ongoing port, not completion of `PLAN.md`.

The three uncommitted prototype-validity source edits were preserved separately and excluded: that draft was not yet connected to generated handlers. All tested artifacts are frozen and SHA-256 checked. Current engine archives and runners additionally match the named-stage evidence. `provenance.json` identifies source, archives, binaries and the excluded draft digest.

## Octane

Original 21 bytecode files, original correctness checks and Score version 9. Every full run reports `bytecode_files_loaded=21 source_files_loaded=0` and all 17 component scores. C is O2, generated handlers O3, without PGO or LTO. Both archives are linked with the same runner object. Four executables receive the same untimed Richards warmup in addition to normal suite warmups. Three serial rounds reverse/alternate order; no build, profiling or test262 execution overlaps these timings. AC power and thermal status are recorded at both ends.

Scores below are geometric means of the three official totals, not reconstructed totals. Positive percentage means higher score. The throughput column excludes the two latency components and is diagnostic, not an alternative official score.

| Mode | Baseline | Named IC | Change | Throughput components |
|---|---:|---:|---:|---:|
| Ordinary | 8288.21 | 8099.86 | -2.27% | -2.54% |
| TOS cached | 8969.92 | 8630.98 | -3.78% | -4.06% |

| Variant | Round 1 | Round 2 | Round 3 | Median | Total-score CV | Median peak RSS (MiB) |
|---|---:|---:|---:|---:|---:|---:|
| plain-baseline | 8338 | 8297 | 8230 | 8297 | 0.66% | 664.70 |
| plain-current | 8087 | 8050 | 8163 | 8087 | 0.71% | 668.11 |
| tos-baseline | 9021 | 8933 | 8956 | 8956 | 0.51% | 659.75 |
| tos-current | 8622 | 8654 | 8617 | 8622 | 0.23% | 664.45 |

| Component | Ordinary baseline | Ordinary IC | Change | Cached baseline | Cached IC | Change |
|---|---:|---:|---:|---:|---:|---:|
| Box2D | 10398.00 | 10504.99 | +1.03% | 11912.32 | 11459.00 | -3.81% |
| CodeLoad | 43689.98 | 42773.66 | -2.10% | 43435.04 | 42221.60 | -2.79% |
| Crypto | 3260.66 | 3241.65 | -0.58% | 3531.39 | 3467.45 | -1.81% |
| DeltaBlue | 2019.24 | 1963.98 | -2.74% | 2334.67 | 2236.32 | -4.21% |
| EarleyBoyer | 5957.29 | 5854.95 | -1.72% | 6287.99 | 6164.65 | -1.96% |
| Gameboy | 24059.38 | 21027.20 | -12.60% | 27841.38 | 23510.87 | -15.55% |
| Mandreel | 3261.99 | 3225.79 | -1.11% | 3548.47 | 3545.31 | -0.09% |
| MandreelLatency | 29153.00 | 28984.70 | -0.58% | 32232.95 | 32512.18 | +0.87% |
| NavierStokes | 7690.80 | 7521.57 | -2.20% | 7206.91 | 7213.90 | +0.10% |
| PdfJS | 13444.33 | 13380.95 | -0.47% | 13951.64 | 13713.64 | -1.71% |
| RayTrace | 4552.64 | 4302.55 | -5.49% | 5079.57 | 4655.76 | -8.34% |
| RegExp | 1700.99 | 1693.62 | -0.43% | 1698.29 | 1711.31 | +0.77% |
| Richards | 2018.26 | 2072.00 | +2.66% | 2420.66 | 2351.65 | -2.85% |
| Splay | 10398.32 | 9843.96 | -5.33% | 10968.65 | 10226.63 | -6.76% |
| SplayLatency | 26630.18 | 26613.77 | -0.06% | 29427.06 | 28187.81 | -4.21% |
| Typescript | 34573.33 | 32588.28 | -5.74% | 38247.77 | 35083.98 | -8.27% |
| zlib | 6520.19 | 6506.29 | -0.21% | 7115.83 | 6962.48 | -2.16% |

All three paired official totals decline in both modes. Gameboy, RayTrace, Typescript and Splay throughput decline in all paired runs. Gameboy changes by -12.60% / -15.55% (ordinary/cached). The throughput-only diagnostic also declines, so Splay latency/GC variance does not explain away the overall result. SplayLatency itself remains noisy: ordinary paired changes span -16.15% to +19.40%. No causal claim about a particular cache instruction, GC threshold or code address is established by these whole-suite timings.

The known named-stage limitations remain: metadata guards precede existing fallback lookup for unsupported/prototype cases; true prototype/getter handlers and shared megamorphic/keyed integration are incomplete. These are implementation targets, not a measured attribution of the above regressions. See `NAMED.md` and `NEXT.md`. Profile/white-box attribution and a fresh integrated comparison are required before promotion.

Elapsed suite duration and retired instructions are retained in raw evidence; adaptive benchmark iteration counts mean they are not normalized per-operation speed measurements.

## test262

Fresh executions after all Octane timing finishes. Pristine upstream `7d1c13c5d8f8c6b32893786ed35cdcebd88194d2`, both accepted pre-IC modes and both current IC modes use the same corpus `7ab7fafa0003f73fc85c1b95d88094d33f7eb8bd`, unchanged exclusions/features and the existing upstream harness patch. The shared runner only adds crash breadcrumbs/error checkpoints. Each execution starts with an empty expected-error file. `-u` can return zero on failing tests, so verification additionally requires complete counts and exact error-file equality.

| Engine | Tested | Failed | Excluded | Skipped | New failures vs upstream | Exact upstream error file |
|---|---:|---:|---:|---:|---:|---|
| upstream | 52,644 | 19 | 47 | 903 | 0 | yes |
| plain-baseline | 52,644 | 19 | 47 | 903 | 0 | yes |
| tos-baseline | 52,644 | 19 | 47 | 903 | 0 | yes |
| plain-current | 52,644 | 19 | 47 | 903 | 0 | yes |
| tos-current | 52,644 | 19 | 47 | 903 | 0 | yes |

The 19 failures are shared upstream failures: three using/await-using module export cases and 16 staging/sm cases. All error files match byte for byte, including test identities, source lines and errors. No introduced failure or crash was found, and no new engine correctness fix was required by this run. This is parity with upstream on this configured corpus, not a claim that upstream passes every test.

## Evidence and next gate

Raw per-process scores, resource usage, power/thermal metadata, hashes, full test262 logs/configs/error files and scripts are in `evidence/full-suite/`. `setup.py` uses the frozen engine archives described above; `run.py` runs Octane before test262. The original named-stage `build.py` records how the archives were built. The unfinished source draft is not part of this tested checkpoint.

Keep `68a1166` as the performance baseline. Continue prototype/getter validity, shared megamorphic and keyed implementation and repair measured regressions; then repeat full correctness and whole-suite performance gates. Do not describe this result as a whole-suite IC optimization or completion of the V8-style port.
