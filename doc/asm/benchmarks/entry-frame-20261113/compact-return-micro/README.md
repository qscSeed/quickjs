# Compact return metadata, initial 8-byte-aligned pair

This intermediate candidate is retained as a diagnostic, not the final layout.
Parent state equals parent native SP, so the return reuses the state link. The
duplicate SP slot is removed; caller pool and continuation are paired at 248/256.
Root stays 304 bytes and child 272. C text is identical in both modes. The IR
verifier checks that SP restoration uses the same parent link as PC/VM-SP reads.
138 tests and both-mode smoke/ownership/reentry cohorts pass. Patch is relative
 to c692549. Five serial rounds, 50M iterations, no PGO/LTO or concurrent compile.
No samples excluded. Artifact .obj-entry-frame/compact-return.

| Case / mode | Original ms | Previous ms | Compact ms | Time vs previous |
| --- | ---: | ---: | ---: | ---: |
| call0 / plain | 614 | 636 | 608 | -4.40% |
| call0 / tos | 567 | 600 | 571 | -4.83% |
| call1 / plain | 733 | 743 | 785 | +5.65% |
| call1 / tos | 685 | 702 | 714 | +1.71% |
| missing / plain | 806 | 827 | 793 | -4.11% |
| missing / tos | 849 | 910 | 875 | -3.85% |
| constant / plain | 411 | 404 | 406 | +0.50% |
| constant / tos | 360 | 355 | 358 | +0.85% |

Cached call0 improves 4.83% time vs previous, but call1 regresses 1.71%
(plain call1 +5.65%). A follow-up retains the original 16-byte-aligned metadata
position: caller pool at 256, continuation at 264. No accepted overall baseline
is advanced from this intermediate candidate.
