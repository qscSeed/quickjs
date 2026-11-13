# Rejected experiment: current constant pool in a frame slot

Patch relative to c692549 is retained as candidate.patch. This experiment is
not adopted: normal/cached call gains do not consistently recover the residual,
and constant producers acquire a new frame load. It also requires a larger root
entry (400 vs 304 bytes) to reserve the common private header. Child stays 272.
138 tests and both modes of raw/call/differential/ownership/reentry smokes pass.
Five alternate serial rounds, 50M iterations, C O2, handlers O3, no PGO/LTO.
All samples retained. Artifacts: .obj-entry-frame/frame-pool-final.

| Case / mode | Original | Previous pool GPR | Parent parameter | Frame-pool candidate |
| --- | ---: | ---: | ---: | ---: |
| call0 / plain | 614 | 632 | 619 | 624 |
| call0 / tos | 569 | 597 | 600 | 591 |
| call1 / plain | 730 | 749 | 746 | 738 |
| call1 / tos | 682 | 698 | 698 | 704 |
| missing / plain | 785 | 829 | 902 | 805 |
| missing / tos | 858 | 862 | 900 | 809 |
| constant / plain | 409 | 405 | 408 | 411 |
| constant / tos | 358 | 355 | 357 | 358 |

Times are milliseconds (lower is better). Missing-argument samples are noisy;
call0 cached improves only 1.01% vs previous and remains 3.87% slower than the
original in this cohort. Call1 cached is 0.86% slower vs previous. The root
guard immediate is the only C text word changed. No performance baseline is
advanced. The following experiment retains x27 and removes duplicate parent
SP metadata instead.
