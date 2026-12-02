# Shared-cache capacity candidate

Reference `41e2552` has the `3012801` / `5ac716c` runtime instructions.
Candidate: `4abe220` on `perf/ic-mega-capacity`. This is not performance acceptance;
production runtime remains unchanged until reliable scored comparison.

## Controlled change

The [cell-lifetime study](CELL-LIFETIMES.md) measures substantial Typescript
cell allocation/free churn, with about 99.9% of final frees caused by shared
victim eviction. Cold vectors and actual validity invalidation do not explain
those allocation counts. Eviction alone does not prove subsequent reuse; this
candidate tests that by changing capacity while keeping the existing hash.

Load and store namespaces each grow from 1,024 primary / 512 secondary entries
to 4,096 / 1,024, matching the pinned V8 table capacities. Kind/key/class/layout
guards, mono/poly policy, insertion/victim policy and weak ownership remain the
same. Table storage grows from 98,304 to 327,680 bytes (+224 KiB) in a runtime
which lazily allocates a shared cache. Memory accounting uses the actual size;
the GC thresholds are unchanged. No normal handler C call is added.

Private contract 13 updates masks and load/store table offsets coherently in
C and generated LLVM handlers; serialized bytecode stays version 7. Rebuild all
runtime and native members together. The separate contract-12 active-empty-guard
experiment is not combined. Collision fixtures derive key search, class mask
and simultaneous primary/victim aliasing from the configured widths, preserving
actual collision coverage instead of relying on old hard-coded geometry.

## Correctness

The coherent production builds pass all 205 generator tests. Each native mode
passes 606 shared-cache primary/victim/class/OOM/weak-lifetime/memory checks,
2,968 keyed, 584 prototype, 1,186 transition, 421 ownership and 27,092 raw-bytecode
checks, plus 212 feedback, 264 decoder and 225 compiler-metadata checks. C mode
passes its feedback/metadata/transition fixtures. Both complete pinned test262
runs keep the exact upstream failure bytes: 19/52,644 errors, 47 exclusions,
903 skips. Four ASan shared-cache runs pass (both ABIs, default/zero quarantine).

## Executed allocation reduction

A separate counted C image changes no native handler or root assembly member
relative to this candidate. It uses the preceding study's independent live
enumeration, exact owner reference checks, release-reason accounting and all
144 calibration cases. Three fresh processes per original workload load all
21 version-7 bytecodes and keep original checks with two fixed body iterations.
The selected suite scope includes setup/teardown. These are event counts, not
scores or timed-region percentages.

| Typescript suite-cohort result | Parent, three runs | Candidate, three runs | Count geometric-mean change |
|---|---|---|---:|
| Cell allocations | 244,051 / 240,614 / 235,576 | 142,530 / 136,172 / 127,148 | -43.71% |
| Allocated bytes | 29,178,824 / 28,731,120 / 28,025,952 | 13,600,944 / 12,087,136 / 11,073,920 | -57.37% |
| Final frees caused by eviction | 238,117 / 235,281 / 230,269 | 132,696 / 126,107 / 117,104 | -46.64% |
| Live cell bytes at dump | 417,592 / 383,688 / 375,904 | 774,200 / 781,520 / 775,744 | +98.26% |

Capacity therefore removes real repeated learning/allocation in this workload;
it also retains more metadata. The additional roughly 0.4 MB of live cells is
separate from the +224 KiB table storage. These are dump-point allocations,
not peak RSS or a claim of total memory savings. Remaining churn is substantial;
capacity is not proved to be the only cause or the best final budget/hash.

Splay, Gameboy, Richards, DeltaBlue and RegExp cell-allocation counts are
unchanged. CodeLoad changes 1,251 to 1,250 cells, with 62 to six victim-eviction
frees; that tiny allocation difference is not a claimed performance repair.
Crypto's small normal allocation/cache-lifetime count variation is retained.

## Fixed-work hardware instructions; timing not accepted

Separate uninstrumented production libraries run three rotating parent/current
pairs for eight original fixed workloads, 48 processes. Phase snapshots capture
retired instructions and raw cycles; the original body/checks are unchanged.
Every process observation includes unrelated GUI activity. This diagnostic is
explicitly instructions-only: cycles/times are retained but excluded from
timing analysis. No scored cohort has started.

| Cached selected phase | Retired instruction change |
|---|---:|
| Typescript | -0.88% |
| Splay | +0.20% |
| CodeLoad | +0.01% |
| Gameboy | +0.02% |
| Richards | -0.02% |
| DeltaBlue | +0.01% |
| Crypto | -0.004% |
| NavierStokes | -0.01% |

Typescript pairs are -0.849/-0.849/-0.932%. Splay pairs are
+0.102/+0.121/+0.379%; the positive instruction delta is retained, not called a
speedup or dismissed as timing noise. The smaller remaining differences are
not evidence of proportional elapsed changes. A quiet, three-round non-PGO/
non-LTO scored comparison is still required before promotion. Keep this
candidate independent from active-guard or hash-policy rewrites.

All source patches, flags, manifests, exact test262 records, calibrations,
workload counts, process observations, raw hardware logs and image hashes are
retained under [evidence/mega-capacity](evidence/mega-capacity/README.md).
