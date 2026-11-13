# GC immediate list-transfer experiment: not retained

The retained C source still matches the recorded before hash. This private
candidate fuses immediate list_del/list_add_tail pairs at four GC sites:
decref child, decref sweep, scan promotion and deferred free-cycle headers.
It skips transient NULL poisoning and reads the destination tail after unlink,
including same-list moves. It adds no graph pass, allocation or thread and
changes no threshold/limit. The patch is not applied to retained engine code.

Actual decrement/scan disassembly has 63 static STP xzr,xzr sites before and
none after: two transient pointer stores removed per executed move, not 63
stores removed from every node. Whole-pause measurements remain small and
inconsistent across controls; instruction counts alone do not establish gain.

## Correctness and controls

The old mark walker, child callbacks **and free-cycle driver** are independently
frozen in oracle.inc. Reusing the older inlining oracle's shared callbacks/free
driver could hide a move bug. Both modes pass 400 paired native/ordinary/array/
closure graph cases with sparse properties and accessors: callback, RC, mark,
list and finalizer traces match. Before passes 15,719,276 assertions; candidate
15,742,604, including 648 list permutations against the original unlink/relink
APIs. Same-list, tail, singleton and empty destination cases are included.
Candidate C-core ASan/UBSan passes both modes (leak detection disabled;
generated handler memory is not compiler-instrumented).

Reconstruct quickjs-before.c from the recorded hash and apply candidate.patch
to obtain quickjs-candidate.c before reproducing the private scripts. Matching
support archives are pinned. The actual retained stage-1 native collector is
also timed for the original topology; the new topology uses matched rebuilt
sources. No profile, SIMD, cache or GC setting is changed for scoring.

## Public GC measurements

Original JS_RunGC on ordinary self/next cycles in groups of sixteen, primitive
properties, half the groups surviving. Two external-root layouts keep the same
nodes, edges and survivors: all surviving nodes externally held, or one root
per surviving group. Construction retains default automatic GC. One-root
groups exercise promotion in scan rather than starting with every survivor on
the live list. Exact heap/count/threshold gates match within each cohort and
half the input nodes are collected.

One identical, separately retained warmup per variant precedes each cohort.
All measured samples remain, including slow ones. The 1M cohort has six public
and three separate phase rounds (90 measured processes); the 2M confirmation
has twelve public rounds (120 processes). Both run serially after compilation
and tests; binary hashes and wall/monotonic checks pass. These fixed graphs are
diagnostics, not Splay or overall interpreter scores.

Public thread-CPU medians, milliseconds (lower is better):

| Nodes / roots | Mode | Rebuilt before | Candidate | Change |
| --- | --- | ---: | ---: | ---: |
| 1M / all survivors | Plain | 24.126730 | 23.158188 | -4.01% |
| 1M / all survivors | Cached | 23.559167 | 23.329438 | -0.98% |
| 1M / one per group | Plain | 52.683896 | 52.172542 | -0.97% |
| 1M / one per group | Cached | 53.422813 | 52.272834 | -2.15% |
| 2M / all survivors | Plain | 49.909250 | 50.194729 | +0.57% |
| 2M / all survivors | Cached | 51.348292 | 50.355937 | -1.93% |
| 2M / one per group | Plain | 126.155396 | 122.584750 | -2.83% |
| 2M / one per group | Cached | 123.532000 | 122.550813 | -0.79% |

paired-analysis.json retains log-ratio means and exploratory unadjusted 95% t
intervals. Every 1M interval includes zero. At 2M: all-root plain +0.28%
[-1.39%, +1.97%], cached -0.78% [-2.32%, +0.78%]; one-root plain -2.07%
[-3.90%, -0.21%], cached -1.10% [-2.33%, +0.15%]. One positive contrast among
several exploratory comparisons is insufficient for a general pause claim.
No timing-based trimming or source reversion of bad rows is used. Actual-
control ratios, all CVs and raw data remain archived.

The root layout changes the original scan's cost without changing heap size,
edges or survivors: at 1M, before phase medians are about 9 ms all-root versus
36–38 ms one-root. Each one-root group requires fifteen promotions. Promotion
list work and resulting visit order are useful next targets; cache-miss
attribution remains an inference until hardware events are measured. Free-
cycle medians remain around 8–10 ms here. No multithreaded collector is
implemented, and adding atomics or another work queue is not established as
a full-pause improvement by this experiment.
