# Mainline optimization port and continued execution/GC work

Goal: migrate the mainline optimizations into the LLVM-handler branch, then
continue optimizing actual execution and GC paths. Do not change GC triggers,
thresholds, heap limits or scoring to hide pauses. Threading and algorithm
changes remain in scope; their safety and value require measured evidence.

Source baseline: mainline b795a39, fork point 21542da. The implementation
changes to migrate are c03dec8 and 442c5c5; later mainline commits archive GC
experiments, not additional retained algorithms. Destination starts c7065ca.

| Mainline path | Status in LLVM branch | Remaining verification/work |
| --- | --- | --- |
| Proven linear source-span cache | Stage 1 ported | 3,256,927 boundary/random/UTF-8 oracle checks per mode pass |
| Private threaded RegExp dispatch | Stage 1 ported | 80,452 executions, 1,258 identical compilations, 208 matching rejections; compare whole-suite after the IR batch |
| Ordinary define_field descriptor specialization | Stage 1 ported through existing C bridge | 228 descriptor/ownership/finalizer/OOM assertions per enabled/disabled mode; fast native IR construction remains a separate optimization question |
| Constant GC-child callback specialization | Stage 1 ported | Fixed-heap public-GC and phase measurements; no trigger-policy changes |
| Cached add/mul double pairs | Already native in shared numeric IR; redundant extra shortcut withdrawn | The explicit shortcut regresses Crypto; the repaired shared numeric graph preserves IEEE/overflow/coercion semantics without new C calls |
| Captured-variable branch fusion | Stage 4 ported through a typed composition and original producer continuation | 163 compiler checks; 25,136 raw checks/mode; guard pages; 93 targeted branch-poll checks in old/new/sanitized modes; performance acceptance pending |
| Primitive numeric TypedArray stores | Stage 3 ported through shared typed heap-store graph | 40,376 C-setter/raw-byte oracle checks per mode, old fallback control and C-core ASan/UBSan; performance gate pending |
| Primitive String / fast-array prototype reads | Stage 2 ported; ordinary/extended lookup regions repaired | 61 native oracle/receiver/realm/budget checks per mode and C-core ASan/UBSan; focused Crypto/Box2D regressions restored; accumulated full gate pending |
| Further GC execution optimization | Active investigation | Identify phase/edge costs on representative large live and cyclic heaps; evaluate algorithmic and parallel work without parameter workarounds |

The current VM-owned root/child ABI, SP-relative state, x27 constant pool,
reserved registers and root stack-overflow allowance are preserved. Do not
merge mainline's old handwritten call-frame implementation over the IR path.
No new per-bytecode C calls are introduced. Compact-call entry inlining remains
an independent default-off experiment, not enabled by this port.

Mainline rejected prefetch, batch-FIFO/list rewrites, primitive-array prefix,
builtin array-marker specialization and type hints as unproven latency fixes.
See `git show b795a39:doc/asm/GC_EXPERIMENTS.md` for exact prior controls and
patches; those candidates are not silently reintroduced by this migration.

Stage 1 evidence is under `benchmarks/mainline-port-20261114/`. It includes
ordinary/cached bytecode, call, ownership, interrupt and protocol validation,
143 compiler checks, and 400 differential GC graphs / 14,764,932 checks per
release mode and C-core ASan/UBSan. The GC oracle compares callbacks, RC,
marks, list order and finalizer traces. It retains the default automatic-GC
policy during graph construction. Assembly memory accesses themselves are
not compiler-sanitized; leak checking is disabled in this C-core sanitizer run.

Performance gates are staged: focused RegExp/Splay/PdfJS controls accompany
the runtime port; one complete non-PGO Octane cohort follows the remaining IR
batch. Focused suite scores and fixed-work GC CPU times are not overall-score
claims. Keep the full objective active until the remaining paths and the GC
execution investigation are actually completed and verified.

Stage 2 correctness and audited code-generation evidence is under
`benchmarks/mainline-ir-proto-f64-20261114/`. It introduces a narrowly audited
readonly current-realm prototype-table load, no new reserved register or C
call. Normal and cached property reads share their semantic graph. Cached
add/mul select an optional direct-double branch from the same arithmetic
builder; ordinary arithmetic remains on its existing graph. This is a
correctness checkpoint, not yet an accepted performance-baseline advance.

Stage 3 evidence is under `benchmarks/mainline-ir-typed-store-20261114/`.
The graph has explicit primitive conversion and one scalar-store commit,
followed by the existing receiver-release protocol. Failed guards preserve
the C setter's operands/ownership. A new commit effect avoids inventing a
replaced JSValue owner for raw TypedArray storage. No bytecode-level C call
is added. Complete non-PGO comparison of the accumulated port is next; the
captured-variable fusion and deeper GC investigation remain outstanding.

The accumulated b103259 full non-PGO checkpoint and regression isolation are
under `benchmarks/mainline-full-20261114/`; repair evidence is under
`benchmarks/mainline-ir-repair-20261114/`. The complete suite's positive total
medians did not hide the Crypto and Box2D regressions: both are subsequently
repaired with focused controls before further baseline acceptance. Do not
quote the older 3% incremental IR median as a stable improvement: its runtime
cache control has a valid anomalously low row. The next accumulated full gate
follows captured-variable migration.

Captured-variable migration is now implemented; its correctness checkpoint is
`benchmarks/mainline-ir-captured-20261114/`. Ordinary handler machine code is
unchanged from the repaired predecessor. Cached hits eliminate two dispatches;
misses preserve the original producer ABI. The composite stack effect and
integer comparison reuse the existing descriptions. All mainline mechanisms
now have a retained implementation or an explicit measured redundancy/rejection
decision. Accumulated full non-PGO acceptance is the remaining migration gate.

The independent GC property-metadata snapshot candidate is archived under
`benchmarks/gc-metadata-20261114/`, not retained. Extended exact traces and
sanitizers pass, but public-pause median changes are small relative to
variation and the cached phase diagnostic reverses direction. Default GC
parameters and collection policy remain unchanged. Further scan/free and
parallel execution investigation stays active.

The second independent candidate, immediate GC list transfer without transient
NULL stores, is archived under `benchmarks/gc-list-move-20261114/` and also not
retained. Independent old callbacks/free driver, 648 list permutations, 400
graph pairs and both C-core sanitizer modes pass. Million/two-million-node
public GC controls show small, workload-specific changes; one positive
exploratory contrast does not establish a general pause gain. The root-layout
control localizes much of the long scan to promotion/visit-order work rather
than a changed threshold or simply the heap size. This is a measured direction
for deeper work, not a claim that a parallel collector has been implemented.
