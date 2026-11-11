# Four-round non-PGO performance retest

The250-entry migration and the accepted215-entry control have essentially equal total scores in this batch: ordinary −0.23%, cached −0.45% (ratios of medians). This does not establish a speedup, nor does it establish that every component is regression-free. Ordinary PdfJS, cached Mandreel and cached Splay latency need separate attention.

## Method

Measured 2026-11-11T16:33:17+0800 through 2026-11-11T16:48:46+0800. Four complete rounds /16 serial process runs. The four variants rotate positions, each occupying every position once. No concurrent compilation or tests. Every run is valid, loads the same21 frozen bytecode files and loads zero source files from disk. Octane may itself compile generated strings as part of its workload.

Both modes use handlerO3, C runtimeO2, no PGO and no LTO. Generated handlers emit no static branch weights; the C runtime is unchanged. The pre-existing C libraries match byte-for-byte between215 and250 within each mode. Frozen native source inputs match the250 generator source. Binary hashes are unchanged after all runs. Power was AC and no thermal/performance warnings were recorded at the start/end. These checks do not guarantee constant frequency or an idle OS.

The215 control already contains215 generated handlers; this compares the final35-handler migration, not all IR against the original all-handwritten assembly or against the C interpreter. No generator or runtime code was changed for this retest.

## Total scores

| Mode |215 median |250 median | Change |215 CV |250 CV |
|---|---:|---:|---:|---:|---:|
| Ordinary | 7958 | 7939.5 | -0.23% | 1.72% | 0.46% |
| Cached | 8504.5 | 8466 | -0.45% | 1.24% | 0.76% |

CV is sample standard deviation divided by the mean, across all four samples. The small total-score differences are below the observed per-variant total-score variation. This is an engineering observation, not a formal significance test. No sample is trimmed or discarded.

| Round | Ordinary215 | Ordinary250 | Change | Cached215 | Cached250 | Change |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8197 | 7910 | -3.50% | 8434 | 8351 | -0.98% |
| 2 | 7900 | 7969 | +0.87% | 8418 | 8483 | +0.77% |
| 3 | 7909 | 7906 | -0.04% | 8575 | 8491 | -0.98% |
| 4 | 8007 | 7972 | -0.44% | 8633 | 8449 | -2.13% |

Median of same-round ratios: ordinary -0.24%, cached -0.98%. This differs from taking the ratio of the four-sample medians; both definitions are shown rather than conflated.

## Every component

| Component | Ordinary215 | Ordinary250 | Change | Cached215 | Cached250 | Change |
|---|---:|---:|---:|---:|---:|---:|
| Box2D | 10616 | 10498.5 | -1.11% | 11810 | 12102 | +2.47% |
| CodeLoad | 39260 | 39033 | -0.58% | 39182 | 39670 | +1.25% |
| Crypto | 3333.5 | 3309.5 | -0.72% | 3734 | 3640.5 | -2.50% |
| DeltaBlue | 2002.5 | 2011 | +0.42% | 2304 | 2298.5 | -0.24% |
| EarleyBoyer | 6099.5 | 6062 | -0.61% | 6454 | 6422 | -0.50% |
| Gameboy | 22049.5 | 21948 | -0.46% | 24443 | 24342 | -0.41% |
| Mandreel | 3118.5 | 3117 | -0.05% | 3371 | 3278 | -2.76% |
| MandreelLatency | 26588 | 26588 | +0.00% | 29499.5 | 28165 | -4.52% |
| NavierStokes | 7868.5 | 7834 | -0.44% | 7289 | 7339.5 | +0.69% |
| PdfJS | 13278.5 | 12804 | -3.57% | 13192.5 | 13802.5 | +4.62% |
| RayTrace | 4771.5 | 4767 | -0.09% | 5244 | 5249 | +0.10% |
| RegExp | 1123 | 1119 | -0.36% | 1121 | 1115 | -0.54% |
| Richards | 2044.5 | 2060.5 | +0.78% | 2452.5 | 2485 | +1.33% |
| Splay | 10296.5 | 10227.5 | -0.67% | 10756.5 | 10699.5 | -0.53% |
| SplayLatency | 26404 | 28446.5 | +7.74% | 29562.5 | 24719 | -16.38% |
| Typescript | 34084 | 34294.5 | +0.62% | 37244.5 | 37662.5 | +1.12% |
| zlib | 6386.5 | 6288 | -1.54% | 6790.5 | 6628.5 | -2.39% |

Latency entries are scores: higher is better. A16.38% decrease in SplayLatency score is not a16.38% increase in milliseconds.

## Findings and limits

- Ordinary PdfJS is −3.57%, with every same-round comparison negative. Cached PdfJS is +4.62%, with every same-round comparison positive. Opposite mode behavior is observed; no cause is established by this measurement.
- Cached Mandreel throughput is −2.76% and its latency score −4.52%; both are lower in every round. Cached Crypto is −2.50%, zlib −2.39%. These should not be hidden by the near-flat total.
- Cached SplayLatency is −16.38%. Its215 samples are29011,23814,30114,31277 (CV11.53%);250 samples are24092,25124,26311,24314 (CV4.02%). Three of four same-round comparisons are negative. This is a material observed deficit with substantial variability, not a confirmed compiler/GC root cause. Splay throughput is only −0.53%.
- The earlier two-round cached total deficit of5.26% is not reproduced at that magnitude in this four-round batch. The earlier measurements remain preserved; isolated suite diagnostics do not replace full-suite results.
- This run supports near-flat overall throughput under the measured configuration. It does not justify claiming all performance regressions repaired, nor does it identify specific lowering, layout, ownership or GC causes. No additional PGO run was performed.

## Reproduce and inspect

```sh
python3 tools/bench-asm-codegen.py OUTPUT --bytecode-dir ../quickjs-ic-bench/arm64-bytecode-20261108/bytecode --rounds 4 --order rotate \
  --plain base215=.obj-layered/layer215-final/build/plain/runner \
  --plain final250=.obj-all250/250-checkpoint/plain/runner \
  --cached base215_tos=.obj-layered/layer215-final/build/tos/runner \
  --cached final250_tos=.obj-all250/250-checkpoint/tos/runner
```

- [Raw runs](runs.json): every score, return status, validity and elapsed time.
- [Summary](summary.json): all values, medians, CVs and cross-variant ratios.
- [Metadata](metadata.json): exact execution order, code/bytecode/binary hashes, start/end environment.
- [Provenance](provenance.json): source and shared C-library checks.
- [Logs](logs/): unmodified output from all16 runs.

## Follow-up: SplayLatency mechanism

The [subsequent diagnosis](../splay-latency-diagnosis-20261111/README.md) locates a
large setup-GC / inherited-heap-state effect in this RMS-based score. A new
full-suite recording with the original C libraries reproduced−14.00%; a
separate, diagnostic-only heap/threshold control reduced the gap to+0.43%.
Product GC policy and all measurements above are unchanged. This does not turn
the control into an official score or dismiss the remaining component findings.
