# Native frame initialization: parent as an argument

Lane 0 now carries the parent state; the child base is the current native SP.
The allocation boundary uses `mov x0, x11` after saving parent SP and the return
continuation. No persistent FP/register or larger frame is introduced. Init no
longer reloads the just-stored parent SP. Both normal call and constructor share
the change. The explicit parent-state snapshot policy is removed from frames.py.

137 compiler/object tests pass, including a negative ABI-lane mutation and a
cleanup-store mutation. Both modes pass raw 14292, calls 210 (zero C bytecode
fallbacks), differential 16399, ownership 421, interrupt/reentry 34, and existing
frame/constructor/language smokes. Initialization has explicit write authority
for its variable owned-value area; cleanup retains read authority. Dynamic range
upper bounds remain trusted typed algorithm logic, as before.

The C core text matches the preceding saved-pool version in both modes.
Artifacts are `.obj-entry-frame/parent-final/{plain,tos}`. No PGO/LTO, C O2,
handlers O3. Timing used five serial alternate rounds, 50M iterations per case,
with no compilation or correctness jobs running. All samples/checksums retained.

`original` is the old x27-state artifact; `previous` is 7f9a675 (SP state plus
saved caller pool); `current` adds the parent-parameter change.

| Case / mode | Original ms | Previous ms | Current ms | Current time vs previous |
| --- | ---: | ---: | ---: | ---: |
| call0 / plain | 618 | 625 | 619 | -0.96% |
| call0 / tos | 570 | 594 | 591 | -0.51% |
| call1 / plain | 733 | 743 | 737 | -0.81% |
| call1 / tos | 684 | 703 | 686 | -2.42% |
| missing / plain | 795 | 801 | 865 | +7.99% |
| missing / tos | 850 | 923 | 881 | -4.55% |
| constant / plain | 410 | 405 | 406 | +0.25% |
| constant / tos | 361 | 354 | 359 | +1.41% |

Cached call1 improves in all five paired rounds, median -2.42% time.
Cached call0 only improves 0.51%; it remains 3.68% slower than original in this
cohort. Thus parent reload removal is not established as the principal cause
of the old 5.51% residual. Plain missing-argument results have a higher median
(+7.99%) and substantial within-version variation; do not promote a performance
baseline from this diagnostic. The next controlled candidate removes persistent
constant-pool save/restore costs while retaining the SP-based frame design.
