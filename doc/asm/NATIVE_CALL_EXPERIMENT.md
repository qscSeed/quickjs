# Native-call entry experiment, 2026-11-09

Two native-only shortcuts were tested against `c064083`. Neither fixed-work
experiment established a useful gain, so **neither shortcut is retained in the
production engine**. Ordinary JS calls remain internal to assembly. Existing
native semantic entry points remain unchanged. The expanded call tests are
retained to cover future call/ABI changes.

The first candidate classifies C-function and C-function-data objects in a
small C service, polls once, then invokes the existing specialized native
handler. Other callable classes retain `JS_CallInternal`. The generated
service still saves five callee-saved register pairs, despite bypassing the
generic bytecode-call frame. The frame/realm/padding/exception rules stay in
the existing native handlers.

The second candidate moves classification, polling and current-PC publication
into assembly. Arguments already occupy x1-x6; x28 supplies the context. Tiny
C trampolines tail-branch to the existing native handlers. x23 preserves the
result continuation across C/native-to-JS reentry. Unsupported callable
classes keep the generic path. A one-word control replaces the first native
classification instruction with `BR x16`, forcing the generic entry without
moving any other instruction. The C core and linked symbol addresses match
between each experiment's candidate and generic control.

Five serial rotated fresh-process rounds use identical serialized Octane
bytecode, -O2, no IC/TOS/tracing/sanitizers/LTO in timings. Each process loads
base.js.qbc plus its workload .qbc, resets the original RNG, invokes the
original Setup and TearDown, and times fixed invocations after warmup. Counts
are RayTrace 100/5 warmups, RegExp 20/2, Splay 1000/30. These are diagnostics,
not official Octane scores or a SplayLatency comparison. Intrinsic dynamic
compilation and the engine's GC policy remain unchanged.

| Candidate / same-core generic control, median elapsed change | RayTrace | RegExp | Splay |
| --- | ---: | ---: | ---: |
| C-only specialized entry | -0.16% | +0.21% | +0.36% |
| Assembly native entry | -0.40% | +0.23% | +0.33% |

Negative means less elapsed time. Five rounds with these small, mixed effects
do not establish a reliable gain or assign causal percentages to the complete
Octane regression. They do not support retaining either shortcut as a proven
optimization. Comparisons against frozen `c064083` are archived separately;
they also change linked C/text layout and must not replace the matched controls
when attributing effects to native entry.

The C-only candidate passes release and ASan+UBSan C-core suites. Both
candidates pass the four directed call/raw/ownership/interrupt suites. Do not
transfer the first candidate's sanitizer result to the second. The production
follow-up's sanitizer validation is recorded separately. Assembly memory
accesses are not sanitizer-instrumented; leak detection is off.

Added call checks cover native argument padding and receivers, C-function and
C-function-data cross-realm differences, native-to-JS return/throw, bound/proxy
fallback, float/magic builtins, native tail-call opcodes and interruption before
the native body executes. Ordinary bytecode C-helper fallbacks remain zero.

Evidence is archived under `benchmarks/cache-abi/native-entry/`. Large frozen
binaries and source snapshots remain in sibling artifact directory
`quickjs-ic-bench/arm64-native-entry-20261109/`. Scripts are local experiment
records based on `c064083`, not commands to apply to arbitrary newer source.
