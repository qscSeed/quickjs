# Mainline runtime port, first batch (2026-11-14)

Implementation 010670e adapts c03dec8 / 442c5c5 from mainline b795a39 onto
LLVM-handler parent c7065ca. This batch migrates four runtime paths: proven
source-span caching, private RegExp dispatch, ordinary data-property
`define_field`, and constant-callback GC traversal specialization. It does
not replace the VM-owned root/child ABI or its root stack-overflow allowance.
Default compact-call inlining stays off. Both modes retain the pre-port
handler machine text byte for byte.

Remaining assembly/IR work and the full ongoing GC goal are tracked in
[the migration inventory](../../MAINLINE_OPTIMIZATION_PORT.md). This is not a
claim that the complete mainline migration or GC investigation is finished.

## Correctness

Both modes pass: 14,292 raw cases; 210 native-call checks (zero ordinary/base
constructor C fallbacks); 16,399 differential cases (checksum 3225258874);
421 ownership and 34 interrupt/reentry checks; constructor, field, protocol,
frame-fallback, focused inline-call, language, closure, loop and BigInt checks.
Compiler/build/layout/object tests: 143 pass after Makefile integration.
Portable-C core and RegExp are rebuilt and pass the listed C smoke checks.

New mainline coverage:

- Source positions: 3,256,927 scalar-oracle checks per mode, including UTF-8,
  rewinds, random positions and guard-page boundaries.
- Property definitions: 228 descriptor/ownership/finalizer/OOM checks per
  mode, both with specialization enabled and disabled. Release-before-replace
  order is preserved; property creation still uses the original allocator.
- RegExp: 80,452 executions, 1,258 byte-identical compilations and 208 matching
  rejections. Capture/register slots, allocation and timeout traces match.
  In addition to the ongoing switch/threaded test, a separate oracle compiles
  the exact **pre-port c7065ca** libregexp.c, so a shared-body extraction bug
  cannot pass merely by appearing in both post-port configurations.
- GC: 400 paired native/array/closure graphs and 14,764,932 checks in plain,
  cached and C-core ASan/UBSan builds. Callback, RC, mark, list and finalizer
  traces match the old traversal. The graph fixture retains normal automatic
  GC during construction; no threshold override is used. Leak checking is
  disabled. C-core instrumentation does not instrument assembly memory.

The known integration failures documented in the previous full suite are
not claimed fixed by this batch. No new full-Test262 claim is made.

## Focused non-PGO bytecode controls

C O2, handlers O3; no PGO/LTO, no trace. Three serial alternating rounds per
variant; both original and ported modes use the same 21 frozen QBC files.
Only the named suite runs, so these are **focused diagnostics**, not complete
Octane or full17 acceptance. Compilation and other tests finish first.
All 36 runs are valid; clock discontinuity checks pass; no samples are dropped.
The whole four-path runtime port is compared here, not GC inlining alone.

| Suite/metric | Plain before -> ported | Change | Cached before -> ported | Change |
| --- | --- | ---: | --- | ---: |
| RegExp | 1116 -> 1232 | +10.39% | 1131 -> 1245 | +10.08% |
| Splay throughput | 10390 -> 11115 | +6.98% | 10944 -> 11645 | +6.41% |
| SplayLatency | 28170 -> 29832 | +5.90% | 29410 -> 30875 | +4.98% |
| PdfJS | 13297 -> 13285 | -0.09% | 13709 -> 13656 | -0.39% |

Do not sum these changes, attribute the full Splay gain to GC, or infer an
overall Octane score. Complete non-PGO acceptance follows the remaining IR
migration batch. Raw scores and per-variant CV are retained.

## Fixed-heap GC execution measurements

The benchmark creates ordinary-object groups with self/next cycles and a
primitive property, keeps external roots for half the groups, and calls the
real public `JS_RunGC`. Both GC variants have all other runtime-port changes.
`QJS_ASM_GC_CHILDREN=0/1` is the only algorithm/codegen control. Five alternating
rounds per mode/control; a separate five-round diagnostic brackets the
original four phases. Each process starts a fresh runtime. CPU and monotonic
wall time are recorded; host sleep/clock discontinuity invalidates the cohort.
The benchmark never calls JS_SetGCThreshold or JS_SetMemoryLimit and does not
change GC parameters. It uses the original trigger policy during construction.

Every sample within a heap-size cohort has the same object counts, heap
allocation count and naturally grown GC threshold. For 1M nodes: 1,000,348 GC
objects before and 500,348 after; 146,196,224 heap bytes and 184,181,376 threshold
bytes before collection. This is a mixed cyclic heap, not a Splay heap.

Public GC thread-CPU medians, milliseconds (lower is better):

| Heap | Mode | Original callback | Specialized callback | Change |
| --- | --- | ---: | ---: | ---: |
| 100K nodes | Plain | 1.835084 | 1.552416 | -15.40% |
| 100K nodes | Cached | 1.717000 | 1.629291 | -5.11% |
| 1M nodes | Plain | 24.203375 | 23.194083 | -4.17% |
| 1M nodes | Cached | 24.948208 | 23.063666 | -7.55% |

The larger heap is the relevant tens-of-milliseconds scale; the small-heap
percentage is not a promised real-workload speedup. All samples remain in the
raw data. These native fixed-work times are not official suite scores.

The separately clocked 1M-node phase CPU medians show where work remains:

| Phase | Plain off -> on ms | Cached off -> on ms |
| --- | --- | --- |
| Weak cleanup | 0.000583 -> 0.000583 | 0.000792 -> 0.000750 |
| Decrement traversal | 6.684708 -> 5.601375 | 6.469500 -> 5.389666 |
| Reachable scan / RC restoration | 9.016958 -> 9.072375 | 9.269917 -> 9.296416 |
| Cycle release | 8.778666 -> 9.189250 | 8.649083 -> 8.699834 |

Phase medians belong to the instrumented diagnostic, not the public-GC timing
cohort, and are not additive estimates of a median pause. Callback
specialization mainly improves decrement traversal here; reachable scan and
release still dominate the remaining work. Those paths are the next algorithm
and parallel-execution investigation targets. Parallel mutation cannot be
introduced blindly: current RC updates and intrusive-list changes are ordinary
non-atomic writes, and custom markers/finalizers remain callback boundaries.
No multithreaded collector or pause bound has yet been implemented/verified.

`gc-policy-identity.json` checks that js_trigger_gc, gc_decref, gc_scan,
gc_free_cycles and JS_RunGCInternal bodies equal the pre-port source. The only
collector implementation change in this batch is callback specialization.
The retained fixture and evidence provide a baseline for later algorithmic
changes, rather than redefining the goal as this specialization alone.

## Reproduction and provenance

Build/check commands, source/runner/library hashes and logs are included.
`build.py` rebuilds every changed C support module (core and RegExp), root
assembly and handlers against pinned unchanged support/frontend objects.
Do not substitute a stale pre-port RegExp support object. `gc-build.py` builds
the two callback controls and graph oracles; `measure.py` / `measure-large.py`
run fixed heaps, and the first script then runs the three focused suites.
The private heap fixture must be copied to `.obj-mainline-port-20261114/gc`
under the repository before using those exact historical commands; its relative
include expects that location. Use new output directories for new cohorts.

The imported RegExp body had six trailing-whitespace lines. Their cleanup
changes source/debug checksums but all non-debug sections, symbols and
relocations are identical in both compiled modes (`format-identity.json`).
The timing artifacts remain untouched; original and cleaned source hashes are
recorded rather than silently rewriting historical build identity.
