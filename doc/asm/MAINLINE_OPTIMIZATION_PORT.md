# Mainline optimization port and continued execution/GC work

Goal: migrate the mainline optimizations into the LLVM-handler branch, then
continue optimizing actual execution and GC paths. Do not change GC triggers,
thresholds, heap limits or scoring to hide pauses. Threading and algorithm
changes remain in scope; their safety and value require measured evidence.

Source baseline: mainline b795a39, fork point 21542da. The implementation
changes to migrate are c03dec8 and 442c5c5; later mainline commits archive GC
experiments, not additional retained algorithms. Destination starts c7065ca.

| Mainline path | Status in LLVM branch | Verification / decision |
| --- | --- | --- |
| Proven linear source-span cache | Ported and accepted | 3,256,927 boundary/random/UTF-8 oracle checks per mode; accumulated full suite complete |
| Private threaded RegExp dispatch | Ported and accepted | 80,452 executions, 1,258 identical compilations, 208 matching rejections; accumulated full suite complete |
| Ordinary define_field descriptor specialization | Accepted through existing C bridge | 228 descriptor/ownership/finalizer/OOM assertions per enabled/disabled mode; preserves the mainline helper boundary |
| Constant GC-child callback specialization | Ported and accepted | Fixed-heap public-GC and phase measurements; no trigger-policy changes |
| Cached add/mul double pairs | Already native in shared numeric IR; redundant extra shortcut withdrawn | The explicit shortcut regresses Crypto; the repaired shared numeric graph preserves IEEE/overflow/coercion semantics without new C calls |
| Captured-variable branch fusion | Ported as a default-off experiment | Correctness and object audits pass; complete confirmation still regresses zlib/NavierStokes/PdfJS, so `ASM_CAPTURED_FUSION` is not enabled in the accepted baseline |
| Primitive numeric TypedArray stores | Shared typed heap-store graph accepted | 40,376 C-setter/raw-byte oracle checks per mode, old fallback control and C-core ASan/UBSan; accumulated full suite complete |
| Primitive String / fast-array prototype reads | Shared ordinary/extended lookup regions accepted | 61 native oracle/receiver/realm/budget checks per mode and C-core ASan/UBSan; Crypto/Box2D regressions repaired; accumulated full suite complete |
| Further GC execution optimization | Evaluation complete for the tested candidates | Metadata snapshots and immediate list transfers rejected on measurements; root-layout phase controls and parallel-dependency review recorded; no parallel collector claimed |

The accepted default keeps both `ASM_INLINE_CALLS` and `ASM_CAPTURED_FUSION`
off. All 250 opcode handlers remain generated from IR; normal/cached storage
ABIs share their operation descriptions. Rebuilt default handler/core/root
objects and linked runners match the measured repaired controls in runtime
bytes, addresses, symbols and relocations. [Final identity, checks and scope
audit](benchmarks/mainline-default-20261114/README.md) connect the current source
to the accepted performance baseline.

Complete non-PGO Octane, same-cohort primary medians: plain 7990 -> 8272
(+3.53%), cached 8631 -> 8878 (+2.86%). A separate cached confirmation is
8597 -> 8830 (+2.71%). All paired default/pre-port totals are positive in both
cohorts. These are the measured cohort results, not a guaranteed gain for every
workload. Do not quote the disabled fusion candidate's scores as default scores.
See the [primary cohort](benchmarks/mainline-accept-20261114/README.md) and
[confirmation/decision](benchmarks/mainline-confirm-20261114/README.md).

The [GC execution review](GC_EXECUTION_REVIEW.md) records the retained
callback specialization, two further measured candidates, graph-promotion
cost and why existing non-atomic callbacks/lists cannot simply run in parallel.
Million-node public-GC CPU controls show -4.17% plain / -7.55% cached for the
retained specialization on that graph; no general pause bound or multithreaded
collector has been implemented. GC triggers, thresholds and limits are unchanged.

## Historical checkpoints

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
claims. At this checkpoint, the remaining IR paths and GC execution
investigation were still outstanding; the current decisions are listed above.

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
is added. Complete non-PGO comparison, captured-variable composition and the
deeper GC investigation were outstanding at this checkpoint.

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
now have an implementation or an explicit measured redundancy/rejection
decision. The accumulated full gate subsequently found persistent fusion
losses, leading to the default-off decision above.

The independent GC property-metadata snapshot candidate is archived under
`benchmarks/gc-metadata-20261114/`, not retained. Extended exact traces and
sanitizers pass, but public-pause median changes are small relative to
variation and the cached phase diagnostic reverses direction. Default GC
parameters and collection policy remain unchanged. The subsequent scan/free
and parallel-dependency evaluation is recorded in the GC execution review.

The second independent candidate, immediate GC list transfer without transient
NULL stores, is archived under `benchmarks/gc-list-move-20261114/` and also not
retained. Independent old callbacks/free driver, 648 list permutations, 400
graph pairs and both C-core sanitizer modes pass. Million/two-million-node
public GC controls show small, workload-specific changes; one positive
exploratory contrast does not establish a general pause gain. The root-layout
control localizes much of the long scan to promotion/visit-order work rather
than a changed threshold or simply the heap size. This is a measured direction
for deeper work, not a claim that a parallel collector has been implemented.
