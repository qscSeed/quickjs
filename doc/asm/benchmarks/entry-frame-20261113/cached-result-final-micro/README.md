# Rejected experiment: call-result caching with cleanup code alignment

This candidate retains the existing root/child frame layout (304/272 bytes),
x27 pool and native call ABI. It includes the parent-parameter checkpoint
c692549, then shares native_result_commit between property and invocation
results. Plain builds materialize the result; cached builds hand it directly
to x0/x1 and cached dispatch after argument cleanup. Tail/exception behavior
is unchanged. Native cleanup function entries are aligned to 64 bytes through
standard LLVM IR; the alignment is a checked contract setting.

139 compiler/object/CFI tests pass. Both modes pass raw 14292, calls 210 with
zero C bytecode/base-constructor fallbacks, differential 16399 checksum
3225258874, ownership 421, interrupt/reentry 34 and frame/language smokes.
C core text is unchanged. Before alignment, plain handler text equals c692549
byte-for-byte; alignment only changes placement/padding. No frame-layout
experiment from frame-pool-micro or compact/aligned-return-micro is adopted.

Five serial alternate rounds, 50M iterations, C O2, handlers O3, PGO/LTO off.
No concurrent compile/correctness jobs. Equal-length executable paths and
copied binary hashes are checked. No samples excluded. Times below are medians
in milliseconds (lower is better); raw wall and process CPU samples remain.

| Case / mode | Original x27-state | Before (7f9a675) | Candidate | Time vs before | Time vs original |
| --- | ---: | ---: | ---: | ---: | ---: |
| call0 / plain | 618 | 620 | 616 | -0.65% | -0.32% |
| call0 / tos | 578 | 593 | 586 | -1.18% | +1.38% |
| call1 / plain | 732 | 767 | 743 | -3.13% | +1.50% |
| call1 / tos | 689 | 720 | 669 | -7.08% | -2.90% |
| missing / plain | 793 | 921 | 809 | -12.16% | +2.02% |
| missing / tos | 906 | 857 | 881 | +2.80% | -2.76% |
| constant / plain | 408 | 403 | 405 | +0.50% | -0.74% |
| constant / tos | 354 | 355 | 354 | -0.28% | +0.00% |

Cached call0/call1 time improves 1.18%/7.08% against before. Compared with
original, cached call0 remains 1.38% slower and call1 is 2.90% faster. The old
5.51% call0 residual is reduced in this cohort, not proven eliminated. Cached
missing is 2.80% slower against before and 2.76% faster against original; its
within-version variation is large, so no stable improvement there is claimed.
In particular do not promote an overall performance baseline from these micros.
Targeted Richards/Box2D follow-up is recorded separately.

The 64-byte alignment setting is **not adopted**: targeted Box2D fell 4.07%
in the first three-round cohort. In a separate cached-only isolation, the aligned
candidate trails the unaligned result-cache candidate in all three rounds
(median -3.54%). See [targeted validation](../cached-result-focus/README.md).
The active implementation retains default LLVM alignment.
