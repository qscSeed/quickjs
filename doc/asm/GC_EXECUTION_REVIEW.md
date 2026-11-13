# GC execution review, 2026-11-14

This checkpoint evaluates execution cost with the existing collector and
default GC policy. It does not claim to eliminate long pauses or implement a
parallel collector. Thresholds, heap limits, collection frequency and scoring
are not used as optimization controls.

## Retained improvement

The mainline constant-callback specialization is retained for ASM builds.
`mark_children` is inlined into the decrement, live restoration and dead
restoration walks, exposing each constant child callback to the C optimizer.
It preserves traversal, reference-count rules and finalizer order. The C-only
interpreter keeps its original lowering.

The [runtime-port measurements](benchmarks/mainline-port-20261114/README.md)
include a disable control using the same algorithm, graph and GC policy.
On the million-node public `JS_RunGC` diagnostic, process thread-CPU medians
change from 24.203375 to 23.194083 ms in plain mode (-4.17%), and 24.948208 to
23.063666 ms in cached mode (-7.55%). These are fixed-graph results, not a
general pause reduction or an Octane-wide gain. Separate phase instrumentation
locates the principal improvement in decrement traversal; it is not included
in the primary public-GC timings.

## Additional experiments and decisions

| Candidate | Mechanism | Decision |
| --- | --- | --- |
| Stable object metadata | Keep shape property count and property storage snapshots across specialized child callbacks | Not retained: small, inconsistent public-pause changes; cached phase control reverses direction |
| Immediate list transfer | Fuse unlink/relink and omit transient NULL stores | Not retained: concrete store reduction, but small workload-dependent public-pause effects; confirmation is mixed |

The [metadata experiment](benchmarks/gc-metadata-20261114/README.md) and
[list-transfer experiment](benchmarks/gc-list-move-20261114/README.md) retain
candidate patches, independent before implementations, complete samples,
checks and C-core sanitizer evidence. Rejected candidates are not present in
the retained engine. Earlier mainline prefetch, batch-FIFO/list, primitive-array
prefix and built-in marker experiments are also not silently enabled; see
`git show b795a39:doc/asm/GC_EXPERIMENTS.md`.

The list-transfer experiment also varies root layout while keeping node count,
edges and survivors fixed. At one million nodes, the original scan phase costs
about 9 ms with every surviving node externally rooted, versus 36–38 ms with
one external root per sixteen-node live group. Each latter group requires
fifteen promotions. This localizes a substantial cost to promotion and visit
order, beyond heap size alone. Cache misses are a possible explanation, not a
measured hardware-event attribution. Public-GC and instrumented-phase cohorts
are separate and must not be combined as an exact phase budget.

## Why the current walk cannot simply run on several threads

The relevant dependencies are visible in `quickjs.c`:

- `gc_decref_child` changes non-atomic reference counts and can move the target
  between intrusive lists. Two parents can reference the same target.
- `gc_scan_incref_child` uses the count transition from zero to one to promote
  a child onto the very list being traversed. This is graph-dependent discovery,
  not a set of independent array iterations.
- `mark_children` invokes class-specific `gc_mark` callbacks and traverses
  contexts, modules, closures and asynchronous frames. The class callback API
  does not establish that user callbacks are safe to execute concurrently.
- `gc_free_cycles` runs destructors with runtime state, deferred frees, weak
  references and finalizers. The existing sequence is observable and relies on
  non-atomic ownership operations, including inline APIs in `quickjs.h`.

Consequently, dispatching the existing callbacks to worker threads would have
data races and competing list edits. Atomic reference counts alone would not
make the lists, discovery protocol, callbacks or destruction safe. No parallel
speedup is inferred from core count.

A separate design could freeze graph membership, enumerate known built-in
edges into private buffers, reduce counts on an owning thread and retain
callback/destruction ordering there. It would add snapshot storage, graph
passes, synchronization and a fallback for external class callbacks. Shared
shapes and other high-fan-in targets also make per-edge atomic updates an
uncertain alternative. This is an unimplemented design direction, not an
accepted optimization or a reason to change global ownership APIs now.

## Next evidence needed for a larger algorithm change

The most useful next target is scan promotion/visit order on long live chains,
with shared-shape/high-fan-in and mostly-dead controls. A replacement needs to
beat complete public-GC time, including setup and teardown; counting fewer
stores or timing only a worker loop is insufficient. Use the independent old
walker **and old free driver**, compare RC/marks/list order/finalizer traces,
and retain weak-reference, foreign-class and allocation-failure behavior.
The current oracle shares no changed list-transfer callbacks with its old
control. C-core sanitizers do not instrument generated assembly, and leak
checking is disabled in the recorded sanitizer cohorts.

The present investigation therefore retains the measured callback
specialization and closes the two tested speculative candidates without
promoting them. Larger concurrent or collector-algorithm work remains a
separate engineering proposal; no such implementation is included in this
checkpoint.
