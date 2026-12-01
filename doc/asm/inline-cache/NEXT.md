# Next integration after explicit feedback vectors

See [MEGAMORPHIC.md](MEGAMORPHIC.md) for current correctness, full-suite regression and RayTrace white-box evidence. The accepted baseline is still `68a1166`. Shared caching is implemented; the original required keyed paths, applicable store transitions and performance acceptance remain open.

Explicit feedback slot operands and compact vectors are implemented: [FEEDBACK-VECTOR.md](FEEDBACK-VECTOR.md). Version 6 rejects old serialized bytecode explicitly; benchmark inputs are regenerated from the identical pinned sources. Runtime vectors remain lazy and fresh on roundtrip. Keep the immutable baseline and retain the full objective.

The major new CodeLoad regression is repaired by the [final bytecode writer](BYTECODE-WRITER.md). Against the allocation-repair stage, isolated CodeLoad improves +10.22%/+10.04%; versus shared-cache control it remains −0.71%/−0.74%, which is not declared to be noise. The extra encode/copy/remap pass is gone. Source/jump positions come directly from instruction output; all 21 outputs remain byte-identical and all three execution modes keep exact upstream test262 parity. Earlier branch shortening can be revisited with actual final widths if integrated performance requires it. No performance baseline has been promoted.

Next prioritize the measured runtime IC misses, then keyed integration and applicable transitions. Keep all frozen images distinct (`.obj-ic-vector`, `.obj-ic-vector-alloc`, `.obj-ic-writer`).

RayTrace repeatedly constructs empty receiver shapes with unique IDs. A correct specialized empty-receiver/direct-prototype guard or stable constructor initial-layout ownership is needed; explicit vector addressing alone cannot fix these misses. Do not use bare shape addresses, retain arbitrary receivers, add normal hit-path C calls or hand-tune code placement.

## Initial-layout work to implement next

Recheck V8 `JSFunction::EnsureHasInitialMap` and `ConstructorBuiltinsAssembler::FastNewObject`: repeated constructions reuse an initial map. QuickJS only reuses a hashed empty shape while that actual shape stays alive; after its sole instance gains properties, a later construction gets a fresh identity. The diagnostic in MEGAMORPHIC.md already proves this churn dominates RayTrace misses.

A candidate without extra hit-path guards is a bounded weak registry of **live prototype object identity → empty-layout identity**. Canonicalize only standard published empty shapes (`js_new_shape` / `js_new_shape2`); do not canonicalize all of `js_new_shape_nohash`. In particular `JS_NewObjectProtoClassAlloc` privately prefills descriptors without publishing an empty layout and must keep a fresh unique identity. A canonical ID may name repeated representations of the same empty layout with the same live prototype, never another layout or a different prototype object. Two prototype objects sharing their own shape still need distinct root-layout identities. Existing class guards remain necessary.

This is not implemented yet. Prove that structural mutations always change IDs, weak prototype keys are removed before object-address reuse (hook common object destruction before callbacks/free), and the registry retains no objects/realms. Use the already assigned fresh monotonic ID as a new token; never rewind the counter. Optional allocation failure must preserve pending exceptions, counter exhaustion must fail closed, collision/eviction must remain correct, and runtime memory/shutdown bookkeeping must include the registry. Check GC/finalizers, same-shaped distinct prototypes, private object initialization, prototype mutations, getters/missing results and 64-bit IDs in directed tests. If these invariants cannot be established, use a separately verified empty-receiver/prototype handler namespace instead. Do not weaken root guards or rely on bare shape addresses.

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

## Remaining metadata addressing cost

The current hot path still reads state.b then b.feedback. A per-frame feedback pointer, analogous to V8's feedback frame slot, can remove that bytecode-pointer hop without reserving another register or defining a JS FP register. It is a candidate, not a proven free optimization. Measure JS-to-JS call-entry cost as well as property-heavy loops. A possible data-layout improvement is placing bytecode.feedback adjacent to bytecode.cpool so the entry code can pair their loads; verify actual emitted instructions and maintain all ABI assertions. Preserve and restore per-frame state across JS calls/re-entry, and refresh the active frame after lazy feedback preparation. An initially null parent cache must remain correct if recursive/child execution prepares the shared bytecode vector first.

The old PC directory and explicit PC snapshot are removed by the feedback-vector checkpoint. The bytecode now supplies a compile-time index with generated bounds/stride verification. Do not reintroduce PC lookup or place warmed state/pointers in serialized instructions.

## Acceptance still pending

Keep `68a1166` as the accepted original baseline and the ignored frozen images intact. Use smoke checks to keep implementation moving, then one full non-PGO/non-LTO original Octane batch after meaningful integrated work. Full test262 comparisons must keep the same pinned corpus/configuration and all 19 baseline error records. Record primary/poly/mega/prototype/getter/missing/keyed/store/transition counters and actual lifetimes. Ordinary store controls and primitive/array controls cannot be assumed free. Investigate material real regressions. All timing samples, including scheduling outliers, remain retained; no hand padding/order files or selective pooling.
