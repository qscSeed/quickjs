# Complete non-PGO Octane comparison after register selection

The current x27 version has lower official total-score medians in this batch:
**-1.85% plain / -2.16% cached versus the original direct-load version**.
Versus the immediately preceding x19 snapshot/MOV version, it is **-1.07% plain /
+1.91% cached**. These are ratios of three-run medians, not averages of individual
suite changes. No performance baseline is advanced.

## Complete scores

Higher is better. Official totals retain all 17 metrics, including SplayLatency
and MandreelLatency. All samples remain; none are excluded.

| Mode / version | Round 1 | Round 2 | Round 3 | Median | CV |
| --- | ---: | ---: | ---: | ---: | ---: |
| Plain, original | 7901 | 8029 | 7830 | 7901 | 1.27% |
| Plain, snapshot/MOV | 7742 | 7839 | 8001 | 7839 | 1.66% |
| Plain, current x27 | 7755 | 7659 | 7979 | 7755 | 2.11% |
| Cached, original | 8407 | 8226 | 8480 | 8407 | 1.56% |
| Cached, snapshot/MOV | 8071 | 7250 | 8654 | 8071 | 8.83% |
| Cached, current x27 | 8225 | 8029 | 8544 | 8225 | 3.14% |

Current/original within each round:

| Round | Plain | Cached |
| --- | ---: | ---: |
| 1 | -1.85% | -2.16% |
| 2 | -4.61% | -2.39% |
| 3 | +1.90% | +0.75% |

The first two rounds show an aggregate regression signal; both modes reverse
direction in the third. The measured lower medians are not yet a statistically
isolated, stable 2% code-only loss. The high cached snapshot variance also limits
the precision of comparisons against that version. A small improvement in an
isolated microbenchmark does not establish an overall improvement.

## Scope and provenance

This batch prioritizes the requested overall conclusion. No new code-layout or
register-allocation isolation experiment is included, and no generated code is
changed while timing. The earlier proposed cause-isolation tests are deferred.

| Label | Source / artifact |
| --- | --- |
| original | d534f07, `.obj-native-repair/live-callee` |
| snapshot | 7e5b45a, `.obj-state-loads/final` |
| current | a293258, `.obj-register-state/adopted` |

All three use handler O3, C O2, PGO off and LTO off. The frozen C runtime library
inputs are byte-identical between versions within each mode; all originate
from e05db22. GC policy and C layout are unchanged. The x27 build changes only
assembler-guarded register aliases in the generated layout header. The prior
register report records its correctness checks and confirms its handler/root/
linked-qjs text identity against the timed compact candidate.

The benchmark uses all 21 unchanged offline bytecode files, no source-script
loads, default warmup/suite iteration behavior and a fresh process per run.
The existing shared runtime within each complete-suite process is unchanged.
Six binaries execute serially over three rounds, forward/reverse/forward order.
There are no simultaneous compilation, correctness or other benchmark jobs.
All 18 complete runs pass corpus/backend/score-set validation. The batch ran
2026-11-12 17:36:37-17:54:17 Asia/Shanghai.

CPU placement/frequency were not pinned. In round 2, snapshot cached Richards
and DeltaBlue fell about 40% and 33% from their round-1 values; current cached
Typescript also fell about 30%. A spot observation recorded substantial desktop
WindowServer/WezTerm CPU use, without a reported thermal warning. This makes
host interference plausible; it does not prove the cause of any particular
score. The low runs are retained. See `host-observations.json`.

## Component observations

These are changes in individual-suite medians against original, not exact
contributions to the median total:

* Plain: SplayLatency -5.54%, MandreelLatency -5.13%, Splay -3.61%, Mandreel
  -2.71%, NavierStokes -2.55%, PdfJS -2.37%, DeltaBlue -2.02%.
* Cached: DeltaBlue -5.04%, EarleyBoyer -4.50%, RayTrace -3.36%, PdfJS -3.24%,
  Splay -1.73%, SplayLatency -1.65%.

The observations do not support attributing the whole total-score difference
solely to GC latency. They also do not identify constant-pool loads, frame
register allocation or code placement as the cause. All component scores,
including favorable ones, are in `summary.json` and `analysis.json`.

## Reproduction

From the worktree root, use a fresh output directory and the frozen runners:

```sh
python3 tools/bench-asm-codegen.py .obj-register-overall/reproduce \
  --bytecode-dir ../quickjs-ic-bench/arm64-bytecode-20261108/bytecode \
  --rounds 3 --order alternate \
  --plain original_plain=.obj-native-repair/live-callee/plain/runner \
  --plain snapshot_plain=.obj-state-loads/final/plain/runner \
  --plain current_plain=.obj-register-state/adopted/plain/runner \
  --cached original_tos=.obj-native-repair/live-callee/tos/runner \
  --cached snapshot_tos=.obj-state-loads/final/tos/runner \
  --cached current_tos=.obj-register-state/adopted/tos/runner
```

The three build proofs, exact binary/corpus/source hashes and execution order
are retained. `logs.json.gz` preserves every stdout/stderr log. `report.py`
archives completed runs, recomputes medians and validates frozen source/binary
hashes; it never starts benchmarks. The primary percentage is always
`100 * (current median / reference median - 1)`.
