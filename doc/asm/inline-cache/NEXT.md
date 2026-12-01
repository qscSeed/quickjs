# Next integration after guarded prototype handlers

The guarded prototype checkpoint in `PROTOTYPE.md` is correct but still fails the original performance target; the active goal and full requirements remain those in PLAN.md. The next work must remove currently measured prototype/fallback overhead, supply real shared megamorphic behavior and integrate keyed paths. Do not promote the checkpoint or treat its anomalous micro aggregates as gains.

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

Implement the bounded shared runtime megamorphic cache required by PLAN.md. Mega misses must record/update useful handlers instead of permanently bypassing recording. Reuse non-reused root IDs, class/key/kind guards, validity cells and retained bookkeeping; never retain receivers/holders. Eviction and runtime destruction must release keys/cells and memory reporting must include globally owned metadata without charging the borrowed primary mirror twice. Test actual shared hits across different bytecodes, collisions/eviction, invalidation, OOM and GC. Avoid a C call on hits.

Investigate secondary-entry cost and primary selection using the recorded data. A cold-recording recency policy or bounded specialized poly probes is a possible experiment; compare exact hit distributions and elapsed work before changing it. Do not manually tune code addresses.

The profiler's inferred function_entry_count for some asm-terminal handlers is inconsistent with direct executed exit counters. Use the latter, with verified counter-index mappings, rather than adding independently scaled optimized branch weights. Preserve this issue for a separate profile-quality investigation; it does not explain away non-PGO regressions.

## Metadata addressing cost

The current hot path still reads state.b then b.feedback. A per-frame feedback pointer, analogous to V8's feedback frame slot, can remove that bytecode-pointer hop without reserving another register or defining a JS FP register. It is a candidate, not a proven free optimization. Measure JS-to-JS call-entry cost as well as property-heavy loops. A possible data-layout improvement is placing bytecode.feedback adjacent to bytecode.cpool so the entry code can pair their loads; verify actual emitted instructions and maintain all ABI assertions. Preserve and restore per-frame state across JS calls/re-entry, and refresh the active frame after lazy feedback preparation. An initially null parent cache must remain correct if recursive/child execution prepares the shared bytecode vector first.

The current PC directory uses unsigned biased addressing; tests verify the resulting address against the actual allocated map. Preserve canonical bytecode/source/jump/ROM behavior. Do not replace this with opaque assembly memory reads or per-bytecode C calls.

## Acceptance still pending

Keep `68a1166` as the accepted original baseline and the ignored frozen images intact. Use smoke checks to keep implementation moving, then one full non-PGO/non-LTO original Octane batch after meaningful integrated work. Full test262 comparisons must keep the same pinned corpus/configuration and all 19 baseline error records. Record primary/poly/mega/prototype/getter/missing/keyed/store/transition counters and actual lifetimes. Ordinary store controls and primitive/array controls cannot be assumed free. Investigate material real regressions. All timing samples, including scheduling outliers, remain retained; no hand padding/order files or selective pooling.
