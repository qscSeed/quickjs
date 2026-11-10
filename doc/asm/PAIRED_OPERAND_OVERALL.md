# Paired operand reads: complete-suite comparison

Date: 2026-11-10. Engine checkpoint: `630e7e6` (96 operation descriptions).

The complete-suite experiment does **not support adopting paired reads as a
general improvement**. Plain-mode total score is slightly lower in all three
rounds; cached mode is effectively tied with mixed round-to-round changes.
The plain NavierStokes improvement comes with regressions elsewhere, including
PdfJS in both modes. Production lowering is unchanged.

## Matched controls

This changes only operand capture in `get_array_el` and `get_array_el2`, not
all handlers. The paired variant snapshots each materialized operand as full
64-bit payload/tag lanes with `ldp` and reuses immutable SSA values. Cached
top operands use the incoming LLVM formal arguments: their reserved stack
cell may be stale and is never read by this capture. The remaining receiver
is paired normally. Full-width outputs make no zero-extension assumption.

Both control variants have native `.text` identical to the corresponding
production generated objects. Both sides use the natural Makefile
`QJS_LIB_OBJS` archive order, identical C/runtime/root assembly objects within
each mode, and the same runner source. The experimental object is the sole
library-input difference. The earlier standalone diagnostic used separately
linked binaries; its absolute scores are not cross-compared here.

PGO and LTO are off, static branch weights remain off, and LLVM's default
tail duplication is retained. No per-bytecode calls are added. The native
audits find zero normal calls/returns in all 96 plain or 192 cached-module
functions. Each paired mode passes 11,910 raw-bytecode checks and 16,399
differential cases (checksum 3225258874).

## Complete Octane results

The same 21 precompiled bytecode files run through the default complete suite
sequence in every invocation. There is no suite filter or workload source
compilation. Twelve accepted runs execute serially, with no concurrent build
or regression tests. Scores below are medians of three rounds; higher is
better. CV uses sample standard deviation as in the comparison tool.

| Mode | Control total | Paired total | Change | Control / paired CV |
| --- | ---: | ---: | ---: | ---: |
| Plain | 7753 | 7730 | -0.30% | 0.48% / 0.20% |
| Top-of-stack cache | 8149 | 8136 | -0.16% | 0.56% / 0.53% |

Plain control totals: 7810, 7740, 7753; paired: 7750, 7719, 7730.
Within-round changes are -0.77%, -0.27%, -0.30%.
Cached control totals: 8072, 8153, 8149; paired: 8094, 8136, 8181.
Within-round changes are +0.27%, -0.21%, +0.39%. In particular, the cached
median difference alone is not evidence of a repeatable slowdown.

| Component | Plain change | Cached change |
| --- | ---: | ---: |
| NavierStokes | +1.22% | -0.19% |
| PdfJS | -0.96% | -3.05% |
| RayTrace | -1.56% | -0.10% |
| Typescript | -0.32% | -1.98% |
| SplayLatency | -4.86% | +2.71% |

Plain NavierStokes improves in all three rounds. PdfJS declines in all three
rounds in both modes. SplayLatency is volatile (control CV 6.04% plain,
11.71% cached), so its median changes should not be treated as stable gains
or losses. All remaining component scores and their CVs are retained in the
evidence rather than selecting only the improved workload.

## Interpretation and decision

Restoring paired loads helps the plain NavierStokes path, but the benefit does
not generalize to total score or to cached NavierStokes. Fewer load
instructions do not guarantee fewer execution cycles: eager capture can
extend live ranges, constrain scheduling and alter register allocation and
code placement. This experiment includes those effects; it does not identify
which of them causes each regression or isolate an LDP microarchitectural
cost. No claim is made that LLVM tail duplication is at fault.

The total changes are small relative to local variability. Three rounds on
an unpinned machine do not establish a universal advantage or disadvantage.
The comparison rotates the initial variant each round, but cached control
still precedes cached paired in all three rounds, so order is not fully
balanced. Consequently the justified decision is to retain current lowering:
there is no measured overall benefit that warrants forcing paired capture.
Future lowering work should make pairing selective and demonstrate an
overall benefit with additional balanced measurements before adoption.

[Reproducer, raw logs, hashes and audits](benchmarks/paired-overall-20261110/README.md).
