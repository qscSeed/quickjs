# Numeric own descriptors on non-fast arrays

Parent: `d4e4fe6`. This stage fills a measured indexed-handler coverage gap;
it does not reinterpret C-service counts as inline-cache misses. Bytecode v7,
private ABI 11, the C interpreter and the native register convention are
unchanged. No new per-bytecode calls or inline assembly are introduced.

## Representation-specific access

The prior [numeric-service diagnosis](CACHED-NUMERIC-SERVICES.md) established
that Crypto never enters keyed hash/probe blocks. Array + integer-key accesses
whose representation is not fast always went to C. Almost all found existing
ordinary own data descriptors. This work handles those descriptors directly,
without learning a cache entry for every integer property name.

The indexed read handler still tries the existing dense-element path first.
On its representation/bounds failure, a non-fast Array with a nonnegative
integer key searches its current own-descriptor hash chain. A matching ordinary
data descriptor yields the current property slot. Retain the result before
releasing any consumed receiver. All three get_array_el variants share this
operation and preserve their original receiver/key stack effects.

For indexed stores, existing dense updates and TypedArray stores retain their
paths. The non-fast branch uses the same hash lookup, then requires an ordinary,
writable, non-length descriptor before replacing its value. Publish the moved
new owner before releasing the previous owner, including aliases and finalizers.
The existing dense append path remains guarded by its capacity, length,
writability and prototype proofs.

Absent descriptors, getters/setters, special descriptors, readonly writes,
negative and noninteger keys continue through the semantic services. A missing
own descriptor cannot return undefined without checking the prototype chain.
Adding an absent numeric property and array growth remain C operations.

The common lookup is also used by the existing named-store fallback. It reads
current shape/hash/descriptor/property storage; no descriptor pointer survives
a callback. This shares the implementation rather than duplicating ordinary
and cached algorithms or changing ordinary named-property hit semantics.

## Compiler and semantic checks

A checked array_property_slot IR node expresses the result of that lookup.
Its verifier requires the original receiver/key, Array class, non-fast and
nonnegative guards, actual tagged-integer hash lookup, nonempty chain proof
before metadata access, matching atom and ordinary/writable descriptor guards.
Mutation tests erase guards, forge offsets/owners/keys, move metadata access
before the nonempty edge and attempt a raw property-slot bypass and offsetting an already certified slot. The backend
lowers a validated slot to ordinary LLVM loads and address arithmetic. Existing
owner, inherited-root-frame and native-object audits remain enabled.

The full generator suite passes 205 tests. Both native modes pass 2,968 keyed
checks, 421 ownership checks and 27,092 raw-bytecode checks. The new fixture
passes 187 checks per native mode and 186 in the C interpreter. It verifies
colliding numeric names, deletion/reinsertion and GC, all three indexed reads,
compound/postfix stores, receiver-preserving method calls, aliases, finalizer
publication order, retained reads, accessor/prototype fallbacks, readonly errors,
negative keys and single key conversion. Counter assertions prove applicable
accesses avoid the actual C get/set entry, including cold reads.

Both native modes also pass the fixture under ASan with default and zero
quarantine. Each complete pinned test262 run retains the exact upstream failure
file: 19/52,644 errors, 47 exclusions, 903 skips. Conditional test counters are
absent from production images; production C/assembly members are the frozen
parent members, replacing only generated handlers.o.

## Separate event counts and performance

Diagnostic images use the same instrumented C core with parent/current native
handlers. They load all original 21 v7 bytecode files and execute two deterministic
bodies per benchmark with the original workload checks. These event runs are
not scored or used for timing. Actual C-service entries in cached Crypto change
from 2,997,694 reads / 1,727,361 writes to zero reads / 5,634 writes. Typescript
eliminates roughly 706,000 reads; missing elements and new-property stores remain
semantic-service work. Splay has no such C calls; CodeLoad's counts are unchanged.
Small allocation-dependent count variation is preserved in the raw samples.

Uninstrumented fixed-work phase measurements use three rotating rounds against
the frozen original and parent. The selected-suite phase includes selected
setup/teardown, so it is not the official timed region. Versus parent, cached
Crypto reduces instructions 28.26% (all three pairs -28.26%) and cycles 27.04%
(pairs -27.30/-27.10/-26.71%). Typescript changes -0.28% instructions / +0.04%
cycles. Splay is -0.02% / -0.70%; CodeLoad +0.02% / +1.14%; Gameboy +0.23% /
+0.27%. Do not equate these cycle changes with scored improvements or assert
that every pre-existing cached-mode regression is fixed.

## Complete original Octane cohort

Three serial rotating rounds compare original `68a1166`, parent `d4e4fe6` and
this stage, in both native ABIs. Original 21 workloads/checks/scoring are
unchanged. Each image reads its corresponding bytecode schema: frozen original
inputs, or identical v7 inputs for parent/current. PGO and LTO are off. AC power,
caffeinate, no sleep/wake, stable source/binary hashes and no overlapping
build/test/profile jobs are verified. All 18 samples are retained.

| ABI | Original scores | Parent scores | Current scores | Current geometric mean | Versus parent | Versus original |
|---|---|---|---|---:|---:|---:|
| Ordinary | 8360/8357/8367 | 8587/8564/8462 | 8607/8657/8615 | 8626.3 | +1.04% | +3.17% |
| Cached | 9025/8957/8967 | 8875/8957/8820 | 9069/9158/9094 | 9106.9 | +2.51% | +1.38% |

Throughput-only geometric mean versus parent changes +1.26% ordinary / +2.25%
cached; versus original +4.60% / +1.84%. Crypto versus parent improves +20.79%
ordinary / +39.54% cached; versus original +19.90% / +33.12%. Typescript versus
parent is +0.20% / +0.11%, consistent with its small fixed-work benefit.

The full cached cohort also has DeltaBlue -2.78%, NavierStokes -1.86%, RegExp
-1.40% and CodeLoad -0.72% versus parent; those samples are not discarded.
DeltaBlue's pairs are -0.88/-6.61/-0.73%, while its separate fixed-work phase
cycles change -0.24%. NavierStokes pairs are -0.59/-0.39/-4.55%. An isolated
three-round follow-up does not reproduce the DeltaBlue decline: parent
2688/2735/2725, current 2761/2774/2744 (+1.61%, all pairs positive).
NavierStokes retains a smaller decline: parent 7221/7221/7207, current
7143/7157/7192 (-0.73%, all pairs negative). The latter remains a measured
small cost for follow-up; do not label it noise or attribute it to GC without
evidence.
No instruction ordering, padding or function placement is manually adjusted.

Pre-existing cached-versus-original deficits remain: Typescript -4.59%, Splay
throughput -5.65%, CodeLoad -3.92%. Splay latency varies by round; neither it nor
an equal GC count alone establishes the cause of a throughput regression. This
stage repairs the measured numeric coverage gap and improves both total scores,
but does not close the broader IC performance objective.

After timing, a verifier-only follow-up rejects address arithmetic on the
certified slot itself. The full 205-test generator suite passes, and both final
native compilations keep byte-identical executable/data/unwind sections,
relocations, symbols and generated assembly bridges. Performance and runtime
validation use those identical production instructions, with the measured
archives unchanged. The separate proof and pre-/post-verifier manifests are
archived alongside the timing source hashes.

Complete scripts, counts, correctness logs, all timing samples, environment and
native-code proof (large JSON files use lossless gzip): [evidence](evidence/sparse-elements/provenance.json).
