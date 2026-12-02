# Feedback vector lifetime study and active-guard candidate

Runtime reference: `3012801` (same production instructions as `5ac716c`).
This is not a new performance acceptance or an overall-score report.

## Count queries instead of inferring heat from misses

The reference allocates feedback at the first eligible observation. A vector
recorded once can serve millions of IR hits, so C recording counts alone cannot
identify a cold vector. A separate diagnostic counts actual bounded IR vector
queries in the first slot's unused reserved word. It increments only after a
non-null vector and a valid index prove that the first slot exists. Disabled
vectors have zero slots and never execute that increment. The slot's unused
header records whether allocation precedes or follows the fixed-work wrapper
checkpoint. No production layout/ABI or state/guard/owner field is changed.

C hooks count allocation bytes and classify the vector before freeing. At dump,
they enumerate live bytecode-owned vectors. Allocated = freed + live and summed
bucket bytes = allocated bytes are asserted for both cohorts. The result
therefore includes vectors freed during work and those still alive before
context teardown. Buckets describe lifetime queries through free/dump, not
queries confined to the allocation phase. Closures sharing bytecode are counted
as one vector, as in production.

The source programs and original native/root audits run before and after
instrumented lowering respectively. Forty-two known-count calibrations cover
named and dynamic reads/writes, two-site reads, 0/1/2/1,000 calls, live/freed
vectors and disabled feedback. Expected one-site queries are max(0,n-1), two-site
queries max(0,2n-1); all exact counts and conservation checks pass. These are
unscored diagnostic images, never timing/PGO evidence.

Each original workload loads all 21 version-7 bytecode files and performs two
deterministic body iterations with the original checks. The suite cohort starts
at the wrapper checkpoint and includes selected setup/teardown and wrapper work.

| Workload | Suite-cohort vectors | Allocated bytes | Never queried vectors | Never queried bytes | Lifetime IR queries |
|---|---:|---:|---:|---:|---:|
| Typescript | 667 | 1,227,528 | 2 | 176 | 162,394,806 |
| Splay | 33 | 16,152 | 2 | 176 | 1,911,032 |
| CodeLoad | 129 | 112,088 | 16 | 2,432 | 4,701 |
| Richards | 47 | 20,648 | 2 | 176 | 505,148 |
| DeltaBlue | 76 | 30,560 | 2 | 176 | 712,403 |
| Gameboy | 381 | 367,864 | 3 | 264 | 45,031,907 |
| Crypto | 64 | 43,584 | 2 | 176 | 1,275,506 |

Typescript's 510 vectors above 255 queries hold 1,115,024 bytes and serve
162,386,672 queries. Vectors with at most seven queries account for only 11,672
bytes there. The common setup allocates 418 vectors / 634,160 bytes, of which
64 / 6,016 bytes are never queried by dump. These are total allocation bytes,
not peak resident memory. The study does not include all validity-cell,
polymorphic-table or store-transition allocation costs.

Do not introduce a warmup threshold on the claim that unused cold vectors
explain Typescript's measured deficit. These data point toward the much more
frequent query path. V8's lazy feedback policy remains a useful reference,
but its policy alone is not evidence of a suitable threshold for this host.

## Conjoined bounds/layout experiment

A candidate combined the nonzero layout and unsigned index bound as a boolean
conjunction, keeping a separate cold missing-vector route to preserve zero-ID
fallback behavior. LLVM emits CMP/CCMP plus one conditional branch instead of
two separate checks. The verifier accepts only conjunction facts on the true
edge; OR, missing operands, inverted unsigned bounds and reversed edges are
rejected. All 206 generator tests, native directed checks, exact upstream
full-test262 parity, four ASan decoder checks and 1,555 cpool/ROM/reentry checks
per native mode pass.

Three uninstrumented fixed-work rounds show small changes: selected-phase
Typescript instructions -0.27%, cycles -0.09%; other cycle changes are also small.
The separate isolated-score cohort is **not accepted as performance evidence**:
Typescript parent varies 34,828/30,584/34,781, current 33,484/27,198/34,809;
Gameboy parent 23,241/28,546/27,993, current 23,060/28,603/28,434. Observed
WindowServer/WezTerm/WeChat activity and complete before/after process snapshots
are retained. All 24 scored samples remain; no outlier is selectively removed.
There is no full-suite acceptance or inferred speedup. This candidate is restored
before the next implementation.

## Active-guard candidate: correctness verified, timing pending

A canonical packed guard is class:u16 | kind:u8<<16. It cannot equal UINT32_MAX,
even for class zero. Initialize every reachable empty primary/shared entry to
that invalid guard; retain shape/key/guard matching. A successful packed field
guard now proves publication, and publication requires a nonzero layout ID.
The common own-field path can omit the separate layout-nonzero branch. Special
handlers and actual miss routes keep explicit nonzero checks, preserving cold
fallback and avoiding unnecessary learning for unidentified layouts.

Preparation, slot clear, megamorphic allocation and megamorphic entry clear all
establish the invalid guard. Normal copies/alias replacements still canonicalize
from class/kind. Recording a zero-ID handler is declined. The logical private
contract advances to 12; bytecode remains version 7 and physical sizes/offsets
are unchanged. Rebuild C runtime and generated handlers together; the new
handlers must not be combined with old zero-initialized empty metadata.

The new class-zero fixture places a decoy in property slot zero, forces a zero
layout against empty prepared feedback, verifies the semantic result and no
learning, then proves a real class-zero packed guard of zero can still hit after
publication. This distinguishes a valid zero-valued guard from an empty entry.
The guard verifier also rejects omission of the layout check under an old
zero-empty-guard contract.

Final coherent builds pass 206 generator tests; 3,279 feedback checks in C and
both native modes; 331 native decoder/zero-layout checks; native keyed,
prototype and transition checks. These include zero-ID copy/publication
rejection and both shared-cache namespaces. Both complete pinned test262 runs
preserve the exact upstream 19/52,644 errors, 47 exclusions and 903 skips.
All four final ASan decoder runs pass. The initial candidate additionally
passed 225 metadata, ownership and raw-bytecode checks; those sources are
unchanged. The first final-validation attempt was stopped to eliminate a
coordination conflict; its interrupted output is retained separately from the
completed repeat. Native disassembly confirms the common path has no relocated
layout-nonzero comparison. This establishes correctness and emitted work, not a
speedup.
**Scored and whole-suite performance acceptance remains pending.** No accepted
branch is advanced with this candidate without reliable timing.

After final validation, the quiet preflight observes sustained WindowServer /
WezTerm activity (roughly 14–37% / 23–33% CPU). It correctly defers before any
scored process starts. A separate **instructions-only** diagnostic then runs
three rotating parent/current pairs for seven fixed original workloads, 42
processes in total. Every sample records interference; all are retained. Raw
cycles/times are archived for completeness but excluded from timing analysis.

| Cached selected phase versus `3012801` | Retired instruction change |
|---|---:|
| Typescript | -0.31% |
| Splay | -0.06% |
| CodeLoad | -0.03% |
| Gameboy | -0.79% |
| Richards | -0.82% |
| DeltaBlue | -0.46% |
| Crypto | -0.09% |

Gameboy pairs are -0.792/-0.792/-0.798%; Richards -0.818/-0.829/-0.799%.
Typescript varies -0.072/-0.272/-0.590%; Splay and CodeLoad are not uniformly
lower. These establish reduced executed work on several hot workloads, not a
score gain or a resolution of the historical cached deficit. An optimized
nonzero test can be one CBZ instruction; do not assume that every source-level
comparison removes two machine instructions or that every query takes an own
field hit.

Shared coordination uses /Users/wangyimin/workspace/meituan/PERF_STATUS.json,
held exclusively for compilation, validation and measurement. A new scored
cohort also needs a quiet preflight; it defers if unrelated CPU work is observed.

Complete calibration, source patches, final validation, both rejected and current
measurements, process observations and image hashes are retained under
[evidence/feedback-lifetimes](evidence/feedback-lifetimes/README.md).
