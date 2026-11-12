# Analysis of the cached -4.53% result

Compared binaries are the pre-batch 987b144/cd1d021 baseline and final 86cdf5f
native/frame IR migration. Production source, libraries and runners are unchanged
by this investigation. This analysis does not supersede the official raw scores.

## What contributes to the score

Octane here has 17 equally weighted metric ratios in the geometric mean. The
analysis averages paired per-round log ratios, whose total is -4.5349% (rounding
accounts for the small difference from the official median-score ratio -4.5331%).

| Metric | Original full-suite median change | Share of net log loss |
| --- | ---: | ---: |
| SplayLatency | -28.79% | 44.08% |
| RayTrace | -13.43% | 18.60% |
| Splay throughput | -11.84% | 15.98% |
| Remaining 14 metrics, normalized geometric mean | -1.20% | 21.35% |

Thus the three largest items account for 78.65% of the observed net log loss.
Only excluding SplayLatency, as previously allowed for GC latency gating, leaves
a -2.72% normalized result over the other 16 metrics. These diagnostic exclusions
are not official scores and are not used to hide or replace any measured result.

The remaining metrics include Richards -3.13%, Crypto -5.62%, PdfJS -5.06%, RegExp
-4.59%, alongside DeltaBlue +0.24%, zlib +4.44% and Mandreel +5.98%. There is no
uniform 4.53% slowdown across opcode workloads. Small real regressions remain
possible; the archived two-round sample is insufficient to attribute each one.

## Reproduction and limits

Existing unprobed three-round isolated tests measured cached RayTrace -0.69% and
Splay throughput +2.28%. The large full-suite drops did not persist there.
This difference is evidence of context sensitivity, not proof of GC causality
for every original full-suite result. The earlier background-process snapshot
also does not prove which measured suite was affected.

New buffered GC/clock diagnostics run the normal preceding suites through Splay,
keeping all 21 bytecode loads and the complete registered suite/root array.
Framework skip arguments only omit suites after Splay. This prefix is not an
accepted full-suite score. Extra diagnostic C-function wrappers slightly change
the initial heap, so the probe cannot retroactively identify events in the old
unprobed run. It can directly test the mechanisms in its own recordings.

One shared, separately GC-probed C object replaces quickjs.o in private library
copies. Only JS_RunGC entry/exit timestamps, thread CPU time, malloc size and the
current threshold are observed. The original GC algorithm and normal policy
remain unchanged. All records are buffered until timing ends. Clock-only runners
are also built, but no clock-only measurement is claimed in this investigation.

## What the new probe actually shows

| Natural prefix diagnostic | Before | After |
| --- | ---: | ---: |
| RayTrace score | 5202 | 5180 (-0.42%) |
| GC events during RayTrace span | 0 | 0 |
| Splay throughput | 10358 | 10415 (+0.55%) |
| Splay latency score | 29755 | 29178 (-1.94%) |
| Splay measured-loop RMS | 0.78727 ms | 0.78266 ms |
| Largest setup GC | 25.668 ms | 27.590 ms |
| Largest setup pause | 25.853 ms | 27.776 ms |

The measured Splay loop is slightly faster while the latency score is lower.
The largest pauses overlap GC almost completely, and their thread CPU times
(25.653/27.573 ms) closely match wall time. These are actual GC work in these
recordings, rather than merely time descheduled from the CPU. GC-overlapping
samples account for 36.63%/39.64% of the squared pause sums. Four GC events occur
during setup in each variant and none during warmup/measurement.

Natural setup heaps reach different sizes: the final setup GC begins around
118.42 MB before and 123.91 MB after. The unchanged dynamic GC rule inherits heap
state from the earlier time-based suites, which can execute different iteration
counts. A longer setup GC enters Splay's RMS latency metric and can outweigh a
small measured-loop speedup. This mechanism is directly observed here. It does
not establish that GC alone caused the original -28.79% latency result.

A separate **diagnostic-only control** explicitly collects preceding garbage and
sets a 64 MiB initial threshold before Splay starts its own clock. This is never
applied to production code or accepted scores. Both variants then hit identical
GC heap/threshold nodes (approximately 67.11, 100.67 and 151.01 MB). Scores are
Splay 10439 -> 10374 (-0.62%), latency 25820 -> 25465 (-1.37%). Largest setup GCs
are 36.244 -> 37.044 ms. This particular control makes both latency scores worse
than natural operation; it is not a performance fix, nor does it reproduce a
large candidate-specific penalty.

## Conclusion and remaining uncertainty

The arithmetic source of most of -4.53% is known: Splay latency, RayTrace and Splay
throughput. Splay setup GC/RMS amplification is directly demonstrated, with the
production GC rule unchanged. Large RayTrace and Splay-throughput declines are
not reproduced by isolated tests or the new prefix probe. These observations
support substantial context/measurement sensitivity; they do not justify calling
all of -4.53% background noise or declaring no real code regression.

The remaining approximately 1.20% normalized decline over 14 metrics deserves a
quiet-machine paired rerun, especially call-heavy Richards. Fixed-register
copies and frame entry/exit work are plausible small costs, not a confirmed
attribution from this investigation. No production optimization is introduced on
that hypothesis. The stable performance baseline remains unchanged.

## Artifacts and reproduction

`analysis.json` contains every metric's log contribution, exact RMS reconstruction,
per-phase CPU/wall statistics, long-pause GC overlap and suite spans. Compressed
recordings preserve the raw timestamps. `build-proof.json` records original
library hashes, the shared probed C-object hash, runner hashes and C source hash.

From the worktree root, with new output directories:

```sh
python3 doc/asm/benchmarks/native-continuation-causes-20261112/build.py .obj-cause-reproduce
python3 doc/asm/benchmarks/native-continuation-causes-20261112/run.py \
  .obj-cause-reproduce .obj-cause-reproduce/records \
  --bytecode-dir ../quickjs-ic-bench/arm64-bytecode-20261108/bytecode --rounds 1
python3 doc/asm/benchmarks/native-continuation-causes-20261112/analyze.py \
  .obj-cause-reproduce/records --output .obj-cause-reproduce/analysis.json
```

The recorded build reused `.obj-splay-diagnosis/final-build/quickjs.o` with
`--gc-object`; the builder verified that the instrumented source hash matches.
All four recordings reconstruct the original JS RMS and integer latency score
exactly; no samples were removed. The analyzer also accepts the archived gzip
recordings directly.
