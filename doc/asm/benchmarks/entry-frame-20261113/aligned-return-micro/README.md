# Aligned compact return metadata (not adopted)

Patch relative to c692549 is retained. Pool/continuation pair at 256/264 is
16-byte aligned. Parent SP is restored from the existing parent-state link;
root/child sizes and C text are unchanged. 138 tests and both modes of all
smoke/ownership/reentry suites pass. Five rounds, 50M iterations, all samples
retained, no PGO/LTO or concurrent compilation. Binary copies have equal-length
paths and identical hashes to their originals (equal-path-proof.json).

| Case / mode | Original ms | Previous ms | Aligned ms | Time vs previous |
| --- | ---: | ---: | ---: | ---: |
| call0 / plain | 619 | 633 | 612 | -3.32% |
| call0 / tos | 587 | 602 | 572 | -4.98% |
| call1 / plain | 734 | 761 | 807 | +6.04% |
| call1 / tos | 699 | 712 | 732 | +2.81% |
| missing / plain | 803 | 849 | 767 | -9.66% |
| missing / tos | 891 | 926 | 792 | -14.47% |
| constant / plain | 407 | 403 | 407 | +0.99% |
| constant / tos | 360 | 357 | 356 | -0.28% |

call0 improves, but call1 is consistently slower (+6.04% plain, +2.81%
cached versus previous median), so this metadata optimization is not adopted.
There is also a large original/plain/call0 outlier (1463 ms), which remains
in the dataset. The observations do not isolate an instruction-level cause
of the call1 slowdown. The next candidate keeps the prior metadata and targets
cached call-result stack materialization directly.
