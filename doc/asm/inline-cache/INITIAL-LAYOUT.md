# Stable identities for recreated empty layouts

Parent: `0ec0e96`. Accepted performance baseline remains `68a1166`.

RayTrace repeatedly calls constructors which read `this.initialize` before adding
own properties. QuickJS's hashed empty shape is shared only while the physical
shape remains alive. Once an instance gains properties and releases its old
shape, the next construction can receive a fresh layout identity even though
its empty layout and live prototype are identical. An IC guarded by that
identity misses again. Explicit feedback operands cannot fix this churn.

V8's `JSFunction::EnsureHasInitialMap` (`src/objects/js-function.cc:940`) creates
and attaches an initial map to a constructor.
`ConstructorBuiltinsAssembler::FastNewObject`
(`src/builtins/builtins-constructor-gen.cc:340`) loads that map when allocating
instances. The local reference is the pinned V8 revision in PLAN.md. This port
adapts the stable initial-layout identity invariant to QuickJS; it does not add
V8's object representation or keep initial shapes alive.

## Implementation and safety

`quickjs-ic-initial.inc` provides a bounded weak registry from exact live
prototype object identity to ordinary empty-layout identity. It has 32 sets,
four ways per set and 2,080 bytes per active runtime. It reuses the engine's
prototype hash and the fresh monotonic identity already assigned by shape
allocation. A recreated published empty shape may reuse the same token. Two
different prototype objects cannot share it, even if their own shapes match.

Only `js_new_shape`, the ordinary published-empty wrapper, canonicalizes IDs.
The lower-level `js_new_shape2`, `js_new_shape_nohash`, private descriptor
prefilling and context templates keep their distinct identities. Structural
mutation still changes the identity through the existing invalidation hooks.
Class guards, prototype validity cells, getter reloading and all hit-path
checks remain in place. No receiver, property value, physical shape or prototype
is retained by the registry.

The common object-destruction entry removes a weak key before fields, callbacks
or storage are released. A spare object-header bit records membership, avoiding
a registry lookup on unrelated object destruction. Replacement clears the old
member bit; registry destruction clears all remaining bits and disables future
optional allocation before C finalizers run. Prototype address reuse cannot
recover the dead object's token. The HTMLDDA bit shares the byte but remains
independent; native reads already mask its low bit. The ABI self-check and
directed HTMLDDA tests cover both bits together.

Collision and eviction cause misses, never unsafe hits. Registry allocation is
optional, disables itself on failure and preserves the pending JS exception.
Counter exhaustion returns zero even if an older token exists. Runtime memory
reporting includes the registry. `JSObject` size and all native offsets remain
unchanged. Actual handler and assembly archive members are byte-identical to
the parent; this change adds no normal hit-path call or instruction.

## Correctness and diagnostic evidence

`tests/test_ic_initial.c` exercises repeated empty layouts, actual shared-bytecode
constructors, different prototype objects with the same shape, private
initialization, own shadowing, prototype mutation, live getters, missing
properties, collection, finalizers, actual allocation-address reuse, bounded
collisions/eviction, memory accounting, optional OOM, pending exceptions,
64-bit IDs and exhaustion. Hiding warmed property hash buckets proves that
generated monomorphic and megamorphic loads really hit, including the shared
constructor case. Check counts vary because the fixture searches for actual
allocator reuse and colliding addresses.

C and both native stack modes pass. Both native ASan engine builds pass with
the default allocator quarantine and again with quarantine disabled to demand
actual address reuse. Generated code and support archive members are not ASan
instrumented. Existing 906 layout, 53,488 bytecode, 129 feedback, 242 named,
582 prototype and 577 megamorphic checks pass in both native modes. All 21
bytecode outputs remain byte-identical to the frozen version-6 inputs.

C, plain and TOS complete the pinned full test262 corpus with the same
19/52,644 errors, 47 exclusions and 903 skips. All error files are byte-identical
to pristine upstream; no exclusions or expected failures change.

Separate cold-recording diagnostic builds compare the parent and this change
on isolated RayTrace. Parent: 6,097,766 named-load misses, including 4,927,958
`initialize` misses. New: 1,088,203 named-load misses, including 3,688
`initialize` misses. The latter keep stable root IDs; remaining repeated-ID
misses are not attributed to root-ID churn. The suite is adaptive and executed
work differs, so these counts establish eliminated miss behavior, not an exact
speedup or miss rate. Diagnostic scores are not acceptance samples.

## Uninstrumented performance

Three serial rotating rounds, non-PGO/non-LTO, compare this change with the
writer parent on the original isolated suites:

| Suite | Plain, parent → new | Change | TOS, parent → new | Change |
|---|---:|---:|---:|---:|
| RayTrace | 3409.99 → 3849.31 | +12.88% | 3551.61 → 4040.65 | +13.77% |
| Gameboy | 22918.48 → 23030.29 | +0.49% | 25589.49 → 25432.33 | −0.61% |

A separate full original Octane batch compares the **entire current IC branch**
against the accepted pre-IC `68a1166`, with three serial alternating rounds per
mode and no overlapping builds, profiles or correctness suites. This whole
comparison does not isolate the empty-layout change:

| Mode | Accepted scores | Current scores | Geometric means | Change | Median change |
|---|---|---|---|---:|---:|
| Plain | 8282 / 8306 / 8178 | 8146 / 7345 / 8176 | 8255.15 → 7879.39 | −4.55% | −1.64% |
| TOS | 8941 / 8865 / 8935 | 8540 / 8707 / 8635 | 8913.60 → 8627.06 | −3.21% | −3.36% |

The geometric aggregate of all throughput components changes −3.27%/−3.52%.
This cannot be dismissed as a latency-only regression. Whole-suite RayTrace
still changes −13.35%/−16.18% against the original baseline, despite the
parent-relative improvement. Gameboy changes −5.16%/−8.74%, Typescript
−8.01%/−11.74%, and CodeLoad −2.01%/−1.49%.

The second plain current sample has Splay 3969 versus 9600 in its first sample,
SplayLatency 13657 versus 21953, and NavierStokes 5321 versus 7633. Most other
components remain close. It is retained without reweighting or replacement;
GC/scheduling attribution is unproven. Total-score sample CV is 5.97% for plain
current versus 0.82% for its control, and 0.97%/0.47% for TOS current/control.
Medians provide additional context, not substitute acceptance scores.

All original checks pass, loading 21 bytecode files and zero source files. Full
wall times remain about 56–57 seconds because the suite performs adaptive
work; similar elapsed time does not establish similar throughput. Median RSS
increases about 12.9/15.5 MB over the original baseline, including the full IC
branch's metadata rather than just this 2,080-byte registry.

Evidence: [evidence/initial-layout](evidence/initial-layout), including source,
binary and bytecode hashes, commands, full raw samples, memory/process usage,
ASan variants, exact test262 errors and separate diagnostics. Production images
remain in `.obj-ic-initial`; older frozen images are unchanged.

This is a correctness-verified repair with a measured isolated gain, **not**
performance acceptance of the IC port. Keep `68a1166` as the accepted baseline.
Keyed execution, applicable store transitions and final performance acceptance
remain open. Next investigate secondary-probe/completion cost and feedback
addressing with verified generated CFGs, without hand code-placement tuning.
