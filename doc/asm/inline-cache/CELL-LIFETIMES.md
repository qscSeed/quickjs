# Validity-cell lifetime and eviction study

Reference: `41e2552`, runtime instructions identical to `3012801` / `5ac716c`.
This is an unscored diagnostic. No runtime candidate is accepted by this report.

The preceding [vector study](FEEDBACK-LIFETIMES.md) counts actual vector queries
and rejects unused vector allocation as the main Typescript deficit. It does
not count validity cells, prototype dependency nodes or their replacement cost.
This study measures that missing category directly.

## Independent event and ownership checks

Diagnostic C hooks count successful cell allocations, allocated bytes and
dependency counts; nonnull releases; final frees and their reasons; validity
transitions; and dependency detachment during invalidation. A tag uses the
cell header's existing four bytes of padding. Static assertions preserve the
24-byte header, 24-byte dependency offset and native validity/holder offsets.
No native handler, guard, owner rule, GC threshold or allocation size changes.
All archive members except the diagnostic `quickjs.o` remain byte-identical to
the accepted library.

At the checkpoint, subsequent allocations enter a new cohort. At dump, actual
function feedback and both shared-cache namespaces enumerate unique cells.
Polymorphic primary mirrors are borrowed and excluded from owner counting.
Each cell's reference count must equal the number of owning handler entries.
For each cohort/purpose, allocated = freed + independently enumerated live;
allocated bytes = freed bytes + live bytes. Dump-only scratch memory uses a
separate system allocator account after workload execution, outside JS memory
accounting. It is freed before reporting.

All 144 known-event calibrations pass: load/store purpose, zero/one/three
prototype dependencies, with/without a watched root, one/six owning metadata
entries, invalidation/no invalidation, and three release modes. Release modes
distinguish retaining the function, freeing the function and clearing all
shared entries. The first calibration incorrectly expected freeing a function
to free its megamorphic cell; the independent live enumeration correctly
disproved that expectation. The corrected calibration explicitly covers bounded
runtime-owned metadata surviving function destruction and its later release.
The initial output is retained; it is not an engine regression.

The final calibration also verifies exact release-reason arrays. Local recording,
temporary observations, allocator borrowing, feedback clear, same-guard
replacement, victim eviction and runtime-cache clear are separate causes.
Lifetime invalidations count only a live-to-invalid transition, not repeated
visits to already invalid cells. Detached nodes are counted separately.

## Original fixed-work counts

Each process loads all 21 original version-7 bytecodes and keeps original checks.
The existing fixed driver selects one workload and executes two deterministic
body iterations, with selected setup/teardown inside the suite checkpoint.
There are three fresh processes for each of eight workloads, 24 runs in total.
Printed scores, timings and inferred PGO entry counts are not used.

The table describes cells allocated in the suite cohort through free/dump.
It includes prototype/missing-load cells and allocating-store recipe cells;
it does not claim all engine allocations or a peak RSS estimate.

| Workload | Cells allocated | Allocated bytes | Freed by eviction | Invalidated cells |
|---|---:|---:|---:|---:|
| Typescript | 235,576–244,051 | 28,025,952–29,178,824 | 230,269–238,117 | 110 |
| Splay | 62 | 3,696 | 0 | 1 |
| CodeLoad | 1,251 | 78,504 | 62 | 46 |
| Gameboy | 807 | 56,968 | 0 | 4 |
| Richards | 81 | 5,624 | 0 | 1 |
| DeltaBlue | 200 | 16,192 | 0 | 3 |
| Crypto | 146–151 | 9,488–9,864 | 0 | 1 |
| RegExp | 19 | 1,256 | 0 | 4 |

Typescript frees 230,520–238,402 suite-cohort cells; about 99.9% of those final
frees occur on a shared-cache victim eviction. Only 251–285 occur on same-guard
replacement; none occur on an unpublished local observation or feedback clear.
The 110 invalidations cannot account for that repeated allocation. Missing-load
and store-transition handlers are prominent among actual evictions. This is
evidence of shared-cache churn, not a measured percentage of elapsed time or
an exact hit-rate denominator. Allocation-dependent differences remain visible
across all three processes.

Splay has no such eviction or allocation churn. Increasing shared capacity
cannot be assumed to repair its existing deficit. CodeLoad allocates relatively
few cells; keep its cold compile/free investigation separate.

## Controlled capacity candidate, not acceptance

The pinned local V8 reference uses 4,096 primary and 1,024 secondary entries in
`src/ic/stub-cache.h:88`, with separate primary/secondary hashes in
`src/ic/stub-cache.cc:32`. This engine currently uses 1,024 / 512 in each load/
store namespace. A new candidate on `perf/ic-mega-capacity` changes only the
capacity and matching generated layout constants, retaining the current hashes,
guards, mono/poly policy and owner lifecycle. This separates a capacity effect
from a hashing-policy rewrite; it is not proof that V8's sizes suit this engine.

The bounded shared object grows from 98,304 to 327,680 bytes (+224 KiB) per
runtime which actually allocates one. Memory reporting continues to use its
real size; no GC threshold is changed. Private contract 13 requires coherent
C/runtime/generated-handler rebuilding; bytecode remains version 7. The
contract-12 active-guard experiment is separate and is not combined here.
Collision fixtures now derive their key search, class collision and simultaneous
primary/victim collision from the configured bit widths, preserving real
collision coverage instead of silently testing different buckets.

The [capacity candidate](MEGA-CAPACITY.md) now passes coherent correctness and
the same calibrated count study: Typescript cell allocations fall 43.71%,
allocated bytes 57.37% and eviction frees 46.64%, with additional retained
metadata. Uninstrumented fixed-work instructions fall 0.88% there, while Splay
adds 0.20%. Reliable scored performance remains pending because persistent GUI
work prevents a quiet cohort. Do not promote the candidate or infer a score
gain from fewer allocations/instructions alone.

Complete source hooks, calibration, raw workload records, ownership enumeration,
failure-cause counters and manifests are retained under
[evidence/cell-lifetimes](evidence/cell-lifetimes/README.md).
