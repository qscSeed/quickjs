# GC stable-property-metadata candidate: not retained

Parent b103259; source quickjs.c still matches that parent. This independent
candidate snapshots JSShape.prop_count and JSObject.prop at the start of
the object-property child walk. The three GC child callbacks update only
reference counts, marks and intrusive lists, so these property descriptors
remain stable during that walk. Do not extend this assumption to free_object:
property destruction can run finalizers. No graph pass, list order, collection
trigger, threshold, stack limit or heap-limit change is made.

The patch is **not applied to the retained engine**. proof.json pins both
reconstructable source hashes and support archives; candidate.patch is against
the exact recorded source. The private build includes each source snapshot
directly and uses the existing generated handlers only as matching support.
The scripts retain local .obj paths: reconstruct quickjs-before.c and
quickjs-candidate.c first, check their hashes, then build. The earlier actual
stage-1 native collector is retained as a third control alongside a rebuilt
identical source and the candidate, avoiding acceptance against only a newly
rebuilt baseline.
initial-plan.json preserves the pre-experiment proposal; its preparation-stage
status is superseded by the checked results below.

## Correctness

Expand the existing exact old-source GC oracle with ordinary self/next/value
properties, deleted slots and accessors, in addition to native payload,
array and closure edges. Both ordinary/cached rebuilt controls and candidates
pass 400 differential graph pairs / 15,719,276 checks each: callbacks, RC,
mark, list order and finalizer traces match. Candidate C-core ASan/UBSan in
both modes passes the same checks (leak detection disabled). Generated handler
memory itself is not compiler-instrumented. Source snapshots and fixtures add
no GC threshold setter. Only the correctness fixture uses the established
8 MiB native stack allowance.

## Fixed-heap measurements

Original public JS_RunGC; one million ordinary nodes with self/next cycles
in groups of sixteen, external roots for half the groups, primitive fields.
Construction keeps the original automatic-GC policy. Every one of the 54
samples has 1,000,348 GC objects before and 500,348 after; 146,196,224 heap
bytes and the naturally grown 184,181,376-byte threshold before collection.

Six alternating public rounds for all six mode/control combinations; three
separate phase-diagnostic rounds. Compilation and all correctness/performance
jobs finish before this serial GC cohort. Thread CPU and monotonic wall time
are recorded; clock/hash and identical-heap-state gates pass. No valid sample
is removed; early public samples are considerably slower and remain included.
This is a fixed mixed cyclic heap, not Splay or an overall interpreter score.

Public GC thread-CPU medians, milliseconds (lower is better):

| Mode | Actual stage 1 | Rebuilt same source | Candidate | Candidate / actual | Candidate / rebuilt |
| --- | ---: | ---: | ---: | ---: | ---: |
| Plain | 27.940292 | 28.030521 | 27.569167 | -1.33% | -1.65% |
| Cached | 28.271146 | 28.529229 | 27.808792 | -1.64% | -2.53% |

Public CVs actual / rebuilt / candidate: plain 13.31 / 16.81 / 13.35%; cached
2.78 / 17.66 / 17.77%. The small median reduction is insufficient to establish
a repeatable whole-GC latency gain in this cohort.

Separate phase diagnostics reinforce the limitation: total CPU plain actual
28.322041 -> candidate 27.326958 ms (-3.51%), cached 28.087084 -> 28.502209 ms
(+1.48%). Decref improves in both: actual 6.052792 -> 5.314000 ms, cached
6.037209 -> 5.333792 ms. But scan is 10.816209 -> 10.693458 ms plain and
10.715916 -> 11.418500 ms cached; free is 11.441708 -> 11.096125 ms plain and
10.815166 -> 11.494667 ms cached. Phase medians need not sum to total medians.
Do not use the decref gain alone to claim the user's full-pause goal achieved.
This candidate stays outside retained code; deeper scan/free work remains.

## Parallel execution constraint

The current child callbacks directly update shared non-atomic reference
counts/mark bytes and move headers between intrusive runtime lists. Calling
the existing traversal concurrently would race. Shared shapes also create
high fan-in, so replacing all increments with atomics is not an established
win. A useful parallel proposal needs separately measured edge capture,
partition/reduction and list-repair costs, an OOM fallback and preservation
of custom-marker/finalizer behavior. No multithreaded collector is claimed
implemented or ruled out by this metadata experiment.
