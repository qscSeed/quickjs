# Rejected experiment: call-result caching before cleanup-code alignment

The common native_result_commit operation publishes a pair to x0/x1 and cached
dispatch in the cached build; plain builds still write the owned result slot.
It is shared by property and invocation descriptions. No new C call or ABI frame
layout is introduced. The plain handler text equals c692549 byte-for-byte.
138 tests and both-mode raw/call/ownership/reentry/language smokes pass.
Five serial rounds, 50M iterations, no PGO/LTO. All samples retained.

| Case / mode | Original ms | Previous ms | Candidate ms | Time vs previous |
| --- | ---: | ---: | ---: | ---: |
| call0 / plain | 618 | 630 | 609 | -3.33% |
| call0 / tos | 587 | 595 | 575 | -3.36% |
| call1 / plain | 730 | 750 | 740 | -1.33% |
| call1 / tos | 686 | 704 | 674 | -4.26% |
| missing / plain | 785 | 820 | 853 | +4.02% |
| missing / tos | 884 | 912 | 991 | +8.66% |
| constant / plain | 410 | 410 | 408 | -0.49% |
| constant / tos | 360 | 352 | 355 | +0.85% |

call0/call1 cached improve 3.36%/4.26% time, but missing-argument cached
regresses 8.66%. The return-cache code reduces continuation sizes and shifts
subsequent native cleanup functions; instruction-level attribution of missing
is not established. An alignment screen and longer follow-up are retained
separately. These micros alone do not promote an overall baseline; the isolated parent-commit
comparison and targeted validation are recorded in [cached-result-focus](../cached-result-focus/README.md).

Not adopted: the isolated seven-round parent-commit comparison reproduces a
missing-argument slowdown (+8.52% median time), despite call0 improving 4.26%.
See [targeted validation](../cached-result-focus/README.md). Active code keeps
the preceding materialized call-result protocol.
