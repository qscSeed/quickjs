# Next integration after explicit feedback vectors

Latest integrated stage: [sparse numeric elements](SPARSE-ELEMENTS.md), parent
`d4e4fe6`. Ordinary own numeric descriptors on non-fast arrays now stay in IR;
missing/accessor/error/growth semantics retain their C services. Crypto's about
3 million C reads are eliminated; only about 5.6 thousand absent-property writes
remain. Both ABIs preserve exact pinned test262 parity. Full original Octane,
three non-PGO/non-LTO rounds: versus parent +1.04% ordinary / +2.51% cached;
versus original `68a1166` +3.17% / +1.38%.

The broader performance goal remains open. Cached Typescript, Splay throughput
and CodeLoad still trail the original. The [dense completion investigation](ELEMENT-COMPLETION-EXPERIMENTS.md)
confirms approximately one extra executed instruction per dense read/write after
sparse integration. Common-completion and separate-region candidates preserve
correctness but fail to establish a worthwhile tradeoff; production instructions
are restored byte for byte. Isolated NavierStokes -0.73% remains unresolved.
Do not hand-adjust layout or treat instruction count as proportional speedup.
The [feedback lifetime study](FEEDBACK-LIFETIMES.md) now measures actual IR
queries rather than treating recording counts as heat. Typescript allocates
667 suite-cohort vectors; only two / 176 bytes are never queried, while the
vectors serve 162 million lifetime queries. A cold-vector warmup threshold is
not supported as the main repair. Other allocation/transition costs remain
separate possibilities. The next candidate establishes an invalid empty packed
guard so a successful own-field guard proves publication without an independent
nonzero-layout branch. Contract 12 requires coherent runtime/handler rebuilding;
final correctness passes; reliable performance acceptance remains pending. Accepted
production remains `3012801`, with runtime instructions identical to `5ac716c`.

The [validity-cell study](CELL-LIFETIMES.md) identifies a different cost: three
fixed Typescript processes allocate 235,576–244,051 cells / 28–29 MB, with
about 99.9% of final frees caused by shared-cache eviction and just 110 actual
invalidations. All 144 lifecycle/owner calibrations pass. Splay shows no such
churn. A separate 4,096/1,024 capacity candidate preserves the current hash and
adds 224 KiB to an allocated shared cache. The [capacity candidate](MEGA-CAPACITY.md)
passes complete correctness; Typescript cell allocations fall 43.71%, allocation
bytes 57.37% and fixed-work retired instructions 0.88%. More live metadata and
Splay +0.20% instructions are retained. Performance acceptance is pending; do
not combine it with active-guard or promote either on fewer instructions alone.

Preceding diagnosis/fix: [cached numeric services](CACHED-NUMERIC-SERVICES.md).
Those numeric C calls do not probe keyed ICs. Splitting learning into private
no_inline helpers removes unnecessary C-wrapper frames; this new stage then
fills the uncovered non-fast numeric representation path.

Preceding checkpoint: [compiler-owned feedback metadata](COMPILE-METADATA.md)
removes both lazy bytecode scans and advances serialized bytecode to version 7.
Its targeted performance gate follows the accepted cold-primary publication
stage; older measurements below are historical. The full IC performance goal
remains open.

See [MEGAMORPHIC.md](MEGAMORPHIC.md) for current correctness, full-suite regression and RayTrace white-box evidence. The accepted baseline is still `68a1166`. Shared caching is implemented; keyed execution is now implemented in the [keyed checkpoint](KEYED.md). Applicable store transitions and performance acceptance remain open.

Explicit feedback slot operands and compact vectors are implemented: [FEEDBACK-VECTOR.md](FEEDBACK-VECTOR.md). Version 6 rejects old serialized bytecode explicitly; benchmark inputs are regenerated from the identical pinned sources. Runtime vectors remain lazy and fresh on roundtrip. Keep the immutable baseline and retain the full objective.

The major new CodeLoad regression is repaired by the [final bytecode writer](BYTECODE-WRITER.md). Against the allocation-repair stage, isolated CodeLoad improves +10.22%/+10.04%; versus shared-cache control it remains −0.71%/−0.74%, which is not declared to be noise. The extra encode/copy/remap pass is gone. Source/jump positions come directly from instruction output; all 21 outputs remain byte-identical and all three execution modes keep exact upstream test262 parity. Earlier branch shortening can be revisited with actual final widths if integrated performance requires it. No performance baseline has been promoted.

Keyed execution has now been integrated and correctness-verified; measure this batch, repair its real regressions, then implement applicable transitions. Keep all frozen images distinct (`.obj-ic-vector`, `.obj-ic-vector-alloc`, `.obj-ic-writer`).

RayTrace repeatedly recreated identical empty receiver layouts with unique IDs. The weak registry below repairs that measured source of misses. Remaining repeated-ID misses and hot probe costs still require investigation. Do not use bare shape addresses, retain arbitrary receivers, add normal hit-path C calls or hand-tune code placement.

## Stable initial-layout identities

Recheck V8 `JSFunction::EnsureHasInitialMap` and `ConstructorBuiltinsAssembler::FastNewObject`: repeated constructions reuse an initial map. QuickJS only reuses a hashed empty shape while that actual shape stays alive; after its sole instance gains properties, a later construction gets a fresh identity. The diagnostic in MEGAMORPHIC.md already proves this churn dominates RayTrace misses.

A candidate without extra hit-path guards is a bounded weak registry of **live prototype object identity → empty-layout identity**. Canonicalize only standard published empty shapes (`js_new_shape` / `js_new_shape2`); do not canonicalize all of `js_new_shape_nohash`. In particular `JS_NewObjectProtoClassAlloc` privately prefills descriptors without publishing an empty layout and must keep a fresh unique identity. A canonical ID may name repeated representations of the same empty layout with the same live prototype, never another layout or a different prototype object. Two prototype objects sharing their own shape still need distinct root-layout identities. Existing class guards remain necessary.

This is now implemented and verified: [INITIAL-LAYOUT.md](INITIAL-LAYOUT.md).
Only `js_new_shape` canonicalizes its published empty result; the lower-level
`js_new_shape2` remains private-safe. Destruction removes weak keys before any
callback/address reuse. An object-header membership bit avoids scanning the
registry for unrelated frees. Existing guards and all native handler objects
are unchanged. Cold diagnostic `initialize` misses fall from millions to
thousands with stable IDs. Three-round isolated RayTrace improves
+12.88%/+13.77% versus the writer parent; Gameboy changes +0.49%/−0.61%.
The full integrated comparison against `68a1166` remains negative:
all-sample total-score geometric means change −4.55%/−3.21%, medians
−1.64%/−3.36%, and throughput −3.27%/−3.52%. The plain sample includes a large
Splay/NavierStokes decline; it is retained and its cause is unresolved. The
accepted baseline is not promoted. See the checkpoint for all samples and scope.

Do not weaken the proven invariants when integrating transitions: structural
mutations change IDs, weak prototype keys disappear before address reuse, no
objects/realms are retained, optional allocation failure preserves exceptions,
counter exhaustion fails closed, and collisions only cause misses. Private
prefilled shapes remain outside canonicalization.

## Prototype validity constraints implemented by this checkpoint

Use weak dependency/validity cells rather than pinning receiver/prototype objects through cached values. A cell can own bookkeeping and dependency nodes, with a validity bit and weak holder pointer. Attach dependency nodes to ancestor shapes. A current receiver layout/class guard plus a valid cell proves that its original live prototype chain still reaches the holder before dereferencing that weak pointer. Load current property storage and current values/getters. Retain a selected getter/result before any poll or C callback, then discard cached descriptor pointers; existing selected-getter continuations handle the call and cleanup.

Invalidation must happen before structural mutations, frees and **object shape transitions**. Invalidating only when a destination shape receives a new layout ID is insufficient. In particular:

- `add_property` can find and reuse an existing hashed destination shape; invalidate dependencies on the old shape before assigning the destination, even if the old shared shape remains alive.
- `js_shape_prepare_update` may clone a shared shape; invalidate old dependencies before the clone/assignment. The unaffected objects sharing it may conservatively miss once, but a watched prototype object moving to a new shape cannot leave an old cell valid.
- `resize_properties`, compaction, cloning and freeing must not copy or leave dangling dependency backlinks. Initialize new shape dependency lists explicitly; detach invalidated nodes before freeing shapes. Releasing the last cell reference must unlink its remaining nodes from still-live shapes safely.
- Configurable global function declarations have the existing direct descriptor-update route outside prepare_update.
- Same-kind getter replacement intentionally does not change a shape layout ID. Reloading the live getter is safe. A specialized default TypedArray length handler which omits that reload must instead invalidate/watch getter replacement; otherwise redefining the default getter with unchanged descriptor flags would leave a stale intrinsic assumption. Shadowing and prototype changes must also invalidate before use. Continue loading the actual count, including resized/detached views, rather than caching a numeric length.

A handler-owned prototype-data pointer should have explicit bookkeeping reference counting when copied/replaced/promoted/evicted. The primary polymorphic mirror is borrowed: its array entry owns the atom/data reference. Update/replacement must retain incoming metadata before releasing old metadata if they alias. Shared megamorphic entries need the same lifecycle rules. Metadata may retain keys/bookkeeping, not a receiver or property value; weak holder use needs the validity and root guards.

Generated code keeps the own-data primary case short. Non-data handler dispatch can use a separate typed IR continuation, following the existing generic lookup and selected-getter structure. The verifier now checks prototype/validity guards and rejects deleted/forged guards. Tests must prove successful hits bypass hash lookup, then mutate every guarded link, shadow/delete/redefine descriptors, run GC, destroy dependencies and exercise pending-exception/OOM paths.

## Measured priority: megamorphic and secondary hits

The separate cached Gameboy profile in `evidence/prototype/profile/` directly maps raw IR counters to actual exits. Of 107,187,417 get_field operations, 51,887,018 (48.41%) exit through the megamorphic state into old lookup and 37,101,971 (34.61%) hit a secondary own-data entry. TypedArray length records 8,315,098 real intrinsic hits, yet the isolated score remains 14.60% below pre-IC. Prototype execution alone therefore cannot remove most of the hot fallback work.

The bounded shared primary/victim cache is now implemented and correctness-verified. Its full-suite scores still regress. Use the newer RayTrace counters in MEGAMORPHIC.md rather than treating this older profile as the current hit distribution. It shows that stable prototype chains can still miss on every fresh empty receiver: the root shape is short-lived, and its identity never repeats.

Investigate secondary-entry cost and primary selection using the recorded data. A cold-recording recency policy or bounded specialized poly probes is a possible experiment; compare exact hit distributions and elapsed work before changing it. Do not manually tune code addresses.

The profiler's inferred function_entry_count for some asm-terminal handlers is inconsistent with direct executed exit counters. Use the latter, with verified counter-index mappings, rather than adding independently scaled optimized branch weights. Preserve this issue for a separate profile-quality investigation; it does not explain away non-PGO regressions.

## Probe experiments after initial-layout repair

Both shared own-hit completion and static unrolling were tried, tested and
reverted: [PROBE-EXPERIMENTS.md](PROBE-EXPERIMENTS.md). Smaller code did not
improve the measured suites, and unrolling's small Gameboy gain came with
microtest regressions. Keep the `09cf854` runtime paths. Retain only the
verified compiler correction rejecting reversed vector bounds; regenerated
native text and `qjs` symbols are byte-for-byte/address identical. Prioritize
required keyed execution and feedback addressing rather than further manual
layout-sensitive named-probe experiments.

## Remaining metadata addressing cost

The current hot path still reads state.b then b.feedback. A per-frame feedback pointer, analogous to V8's feedback frame slot, can remove that bytecode-pointer hop without reserving another register or defining a JS FP register. It is a candidate, not a proven free optimization. Measure JS-to-JS call-entry cost as well as property-heavy loops. A possible data-layout improvement is placing bytecode.feedback adjacent to bytecode.cpool so the entry code can pair their loads; verify actual emitted instructions and maintain all ABI assertions. Preserve and restore per-frame state across JS calls/re-entry, and refresh the active frame after lazy feedback preparation. An initially null parent cache must remain correct if recursive/child execution prepares the shared bytecode vector first.

The old PC directory and explicit PC snapshot are removed by the feedback-vector checkpoint. The bytecode now supplies a compile-time index with generated bounds/stride verification. Do not reintroduce PC lookup or place warmed state/pointers in serialized instructions.

## Acceptance still pending

Keep `68a1166` as the accepted original baseline and the ignored frozen images intact. Use smoke checks to keep implementation moving, then one full non-PGO/non-LTO original Octane batch after meaningful integrated work. Full test262 comparisons must keep the same pinned corpus/configuration and all 19 baseline error records. Record primary/poly/mega/prototype/getter/missing/keyed/store/transition counters and actual lifetimes. Ordinary store controls and primitive/array controls cannot be assumed free. Investigate material real regressions. All timing samples, including scheduling outliers, remain retained; no hand padding/order files or selective pooling.

## Keyed checkpoint and next repairs

[KEYED.md](KEYED.md) now implements actual keyed mono/poly/mega/prototype/getter
loads and writable own stores. It preserves the numeric dense/typed paths and
passes full upstream error parity. Standard profile training/use also works; no
LLVM flag workaround or audit exemption is retained.

Whole non-PGO Octane vs the original remains −1.28%/−3.38% in total geometric
means; throughput changes −1.17%/−3.55%. Keep `68a1166` accepted. Keyed microtests
improve canonical reads/stores but fresh concatenated string keys regress
+15.44%/+15.61% consistently. First isolate equal-width string comparison: the
C atom path uses memcmp while the new closed IR primitive compares characters.
An 8-byte loop with an exact remaining-length guard and scalar tail is a candidate
for same-width equality; mixed-width paths must keep code-unit semantics and no
overread. Also compare width-specific hashing against the current per-character
variable shift/mask; changing just that primitive permits a causal A/B. Preserve
standard PGO fixed-frame audits and test length boundaries, collisions and GC.
No unconditional C helper may be added to hide the comparison.

Then measure the two-load state.b → b.feedback addressing cost and applicable
store transitions. V8's `InterpreterAssembler::LoadFeedbackVector` reads its
feedback-vector frame register directly. A frame slot may save a dependent load
but has real call-entry/frame-size/lazy-recursion costs; measure them. The short
JS-call controls in this batch change +2.07%/−2.33%, which is not proof of a cause.
This is an implementation checkpoint, not an accepted performance baseline.

## Changing-name repair

[KEYED-NAMES.md](KEYED-NAMES.md) records the next integrated batch. Same-width
word comparison fixes a long-key cost; changed-name sites now promote directly
to the shared cache while same-name/multiple-layout sites retain polymorphism.
Actual old/new state diagnostics establish that the short four-key cases used
to remain in a linear four-entry list; later long-key cases already reached
shared caching in both variants. The final short-key micros are now faster than
`09cf854`, recovering the previous fresh-key regression. This does not promote
the accepted `68a1166` baseline or complete the required store transitions.

The integrated batch remains −1.11%/−4.19% against original `68a1166` in full
non-PGO Octane (throughput −1.15%/−4.10%). Direct isolated checks against parent
`6f15f71` find cached Gameboy −0.77%, with small Typescript/CodeLoad gains. Keep
that regression open; do not infer its cause from timing or hand-tune placement.
Prioritize the still-required allocating store transitions, including stable
identities for repeated transient layouts, and measure feedback-addressing
cost. Functional requirements and full performance acceptance remain open.

## Allocating store stage

The constraints in TRANSITIONS-NEXT are now implemented: see
[TRANSITIONS.md](TRANSITIONS.md) for recipe IDs, weak prototype validity, allocation
ABI, exact owners and directed hit/OOM proof. All three pinned test262 runs match
upstream exactly. The integrated comparison improves parent-relative totals by +1.66/+2.97%,
but original-relative totals are +0.47/-1.21% and cached throughput is -1.49%.
Material original and parent component deficits remain; 68a1166 stays accepted.
See the checkpoint for all samples and unresolved RegExp/zlib declines.

The x27 addressing candidate is now implemented and fully checked:
[constant-pool feedback checkpoint](CPOOL-FEEDBACK.md). One canonical prefix word
replaces the fixed header word without growing function allocations or frames.
Both stack ABIs use one ordinary IR load at x27 minus eight. All three full
pinned test262 runs still match upstream exactly. Three-round parent-relative
scores change +0.86/+1.02%; throughput changes -0.002/+1.68%. Original-relative
cached total/throughput remain -0.73/-0.25%, with larger Gameboy/Typescript/
CodeLoad deficits. Keep 68a1166 accepted and all .obj-ic-prefix images frozen.

Do not discard the ordinary third-round Richards 1411 sample. Other current
samples are 2503/2489. A separate 32-iteration unscored diagnostic observes no
large C-miss explosion in 16 fresh processes; it does not prove the scored
outlier's cause. Keep its counters separate from release timings. Mixed micro
regressions, including empty/constant controls, are retained in the checkpoint.

Next investigate the own-field class check from semantics, rather than manually
tuning addresses. JS_GetPropertyInternal and JS_SetPropertyInternal first handle
physical ordinary own slots. The earlier IR hash path likewise had no receiver
class guard for those slots. Exact nonzero layout identity plus a field-kind
handler may suffice for LOAD_FIELD/STORE_FIELD; retain class validation for
non-own/getter/intrinsic/transition handlers and shared-cache hashing. This is a
candidate requiring a new proof, not permission to weaken every guard.

Prove any change with distinct classes sharing the exact physical JSShape,
including an exotic get trap, and actual bucket-disabled hits. Nonextensible
own-store controls must prevent generic fallback from hiding a miss. Keep
kind/key/zero-ID/layout mutation/prototype/owner checks and exact upstream parity.
Inspect the emitted primary branch for hoisted class loads before accepting a
smaller source graph. Ordinary CodeLoad also regresses against the prefix parent
in all three samples; investigate its cold C/compile/free work separately.
Avoid optional cold observations when feedback is disabled. Do not repurpose
live jump_offset/cursor_delta or volatile owner scratch, add a JS FP/GPR, hand
pad/order functions, or promote a final baseline on partial gains.


The ordinary-own class-check candidate was tested and reverted:
[exact own-data kind experiment](OWN-FIELD-KIND.md). Physical own slots do precede
exotic hooks across classes, but simpler IR did not establish a useful overall
performance gain. Three-round totals vs a6d435a are +0.25/-0.22%, throughput
+0.17/+0.08%; cached RegExp declines in all three pairs and the mono micro is
slower. Preserve every sample and the source patch. Keep a6d435a's runtime;
regenerated IR/object/assembly bytes are identical. Retained directed tests now
prove own-slot semantics and class-sensitive shared missing-handler collisions.
The accepted original remains 68a1166 and material cached component deficits
are open. Next use exact executed probe-block counters on fixed workloads,
validated against known event counts, before another source-graph rewrite;
do not infer those counts from profiles around asm unreachable exits or manually
tune addresses. Keep diagnostic instrumentation separate from release scoring.


Exact unscored block counters are now calibrated and recorded:
[probe-count checkpoint](PROBE-COUNTS.md). All 16 known-count calibrations and
24 fixed-work suite diagnostics pass without relaxing ABI audits. RegExp has
254639 original-lookup special exits per two fixed body runs. A 3021-check
fixture in each ABI proves a prototype AUTOINIT record stays FALLBACK after
initialization; manually reclassifying immediately enables a real hash-ablated
prototype-method hit. Next repair that specific refresh hole with weak
invalidation and the existing cold path, preserving unsupported/OOM/VARREF
fallback behavior. Then consider the 16.934 million Typescript prototype-method
completions. Production runtime remains a6d435a and overall acceptance is open.


Prototype delayed-initialization recovery is implemented and checked:
[AUTOINIT refresh checkpoint](AUTOINIT-REFRESH.md). An invalid watched fallback
refreshes once through the existing cold path; real unsupported/OOM/VARREF
fallbacks remain safe. Both native fixtures pass 2278 checks, C 1397, plus full
exact upstream test262 parity, ASan and standard-profile checks. Fixed RegExp
method original-lookup exits fall 254639 → 0, with six refreshes and 254818
prototype completions. Scored RegExp improves +1.61/+1.26% vs parent; cached
whole total improves +0.85%, throughput +0.41%.

Retain all ordinary samples: first-candidate Box2D/CodeLoad low values make its
whole total −1.03% vs parent. Isolated parent Box2D also has a low sample; 16
unscored combined initial-layout/probe diagnostics find no large miss explosion.
The actual low scored processes remain unexplained, not discarded. Keep 68a1166
accepted and the full goal active; original cached Gameboy/Typescript/CodeLoad
still have material deficits. Next specialize the hot prototype-data completion
from exact handler kind, preserving class/validity/owner guards and shared ABIs;
measure a coherent batch. Investigate cold CodeLoad work separately.


The prototype-data specialization was tested and reverted:
[prototype-data experiment](PROTO-DATA.md). After the user's fresh-retest
request, all 18 scored processes remained on AC with no sleep/wake event.
Three-round total gains vs ad4e45b are only +0.357/+0.146%; throughput is
−0.005/−0.201%. Cached RegExp and ordinary Gameboy/CodeLoad decline in every
pair. Prototype-method micros improve, but matched own-method controls improve
similarly. Preserve all cohorts separately; no instruction-count speedup claim.

Keep ad4e45b's runtime; regenerated IR/object/assembly bytes are identical in
both ABIs. Retain stronger nonnull/live weak-holder mutation tests for all six
named/keyed loads and every holder path; 198 generator tests pass. Candidate
full upstream parity remains exact (19/52644, unchanged exclusions), with ASan,
bytecode identity and standard-profile checks. The accepted original remains
68a1166; Gameboy/Typescript/CodeLoad deficits and the complete goal remain open.
Investigate cold CodeLoad work and remaining method-completion costs using
measured evidence; avoid manual code-position tuning or weakening guards.


Final bytecode branch compaction is now retained:
[compiler checkpoint](BRANCH-COMPACTION.md). Fixed-work phase clocks identify
late shrinking at about 320 ns/function versus original 95 ns. A prefix sum
plus one compaction preserves the old width decisions and exact bytecode while
reducing the measured phase about 27%. Mixed-stream and boundary oracle tests
pass 306612 checks in all three modes; parser/debug/ROM/serialization tests pass
53488, ASan and full exact upstream test262 parity remain unchanged. All 198
generator tests and the layout check pass; native handler/bridge bytes match.

Three-round full non-PGO/non-LTO means are original 8304/9006, parent 8471/8770,
current 8491/8934 (ordinary/cached). Current vs parent total +0.239/+1.870%,
throughput +0.323/+1.220%, but parent cached Gameboy has a 17728 low and candidate
cached RegExp a 1391 low. Preserve all samples; do not attribute total gains to
the compiler change. Isolated RegExp does not reproduce 1391, but cached is
−0.853% in all three pairs, an open small regression. CodeLoad is +1.183/+0.697%
in the full cohort and +1.149/−0.235% isolated. All scored cohorts stayed on AC
without sleep/wake events and without overlapping builds/tests/profiles.

Independent fixed compile/free scaling work checks both execution outcomes
and identical serialized SHA-256: 8192 branches fall about 103 ms → 4.8 ms in
both ABIs; 32 branches improve about 3–5%. This justifies the compiler algorithm
without claiming a whole-IC speedup. No persistent layout, bytecode version,
GPR, ownership, hot IR or dispatch changes. JumpSlot grows 16 → 20 bytes only
during compilation. Accepted original remains 68a1166. Current cached original-
relative Gameboy/Typescript/CodeLoad still trail about 4.83/6.84/3.81%; the full
IC objective and its performance acceptance remain open. Next correlate actual
hot probe/completion and cold prepare/free costs with fixed original work before
further rewrites. Preserve guards and do not manually tune code positions.


The canonical guard-forwarding experiment was tested and reverted:
[guard snapshot](GUARD-SNAPSHOT.md). It removes two redundant special-handler
metadata loads (one becomes bit extraction), passes all semantic/ABI gates and
200 generator tests, and improves warmed prototype-method micros about 4.4%.
Full three-round totals vs db57c0d are −1.271/−0.240%, throughput −0.933/+0.253%;
Gameboy is essentially flat and Typescript +0.418/−0.018%. Ordinary zlib declines
in every pair. Keep all samples; do not promote the micro result to whole-suite
acceptance. Fixed-work OS counters and calibrated event counts explain the
small eligible-work share: about 3.27m/17.41m special rechecks in Gameboy/TS versus
5.8b/23.8b process instructions. The broader ordinary regression is not fully
attributed. Preserve candidate sources, standard-profile/full test262/ASan
checks and both micro cohorts in evidence.

Production runtime is restored to db57c0d. Retain canonical-publication tests
(205 checks per ABI/C) and typed unguarded IC-entry rejection coverage. All 199
retained generator tests pass; regenerated IR/object/assembly bytes match the
parent in both ABIs. Original accepted baseline remains 68a1166 and the entire
IC correctness/performance objective is active.

At the user's request, the other eleven suites now have an audited fixed-work
inventory (22 fresh processes, 16 calibration cases), plus ten separate actual
C-boundary inventories: [broader suite review](SUITE-REVIEW.md). These include
setup plus two deterministic body runs and are not timed-region profiles.
Current retained Splay throughput is −3.34/−5.67% vs original; EarleyBoyer
−1.90/−2.69%, both lower in every pair. Their named reads are about 94.05/99.83%
own hits; prioritize ordinary-own probe/metadata work and stores, preserving
class/key/layout/lifetime/OOM guards. Evaluate compact hot feedback versus rich
cold handler data from V8 before further special-only rewrites; do not manually
tune code addresses or drop bounds checks.

PdfJS has about 1.035m original-IR routes but only 34041 actual js_asm_rt_get
C calls in this fixed workload. 33410 are numeric .charAt queries from the
Type1 command classification, not charAt builtin invocations. This is a concrete
secondary primitive-lookup target requiring realm/prototype/getter proofs, not
a million-call C-bridge opportunity. Crypto's original-relative −3.23/−4.48%
needs setup/GC/body separation; tiny C field-get counts do not rule out other
C/runtime work. Ordinary RegExp's apparent +15.93% is influenced by the original
1129 low sample, retained rather than discarded.
