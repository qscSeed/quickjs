# Read-only follow-up audit; not implemented or measured

Current source is authoritative: js_ic_new_shape_id returns zero when the RT
counter equals UINT64_MAX; the counter does NOT wrap to zero. Otherwise it
preincrements. Do not use a zero RT counter as an exhaustion test.

Observed eager work to quantify before changing behavior:
- js_new_shape_nohash creates a fresh ID; ordinary js_new_shape may immediately
  replace it with an existing weak initial-layout ID.
- js_clone_shape_data creates a fresh ID even for js_ic_store_begin's private
  observation copy, which immediately restores the source logical ID.
- add_shape_property creates an ID; js_ic_store_allocate may then replace it
  with the already validated private transition target ID. Shared destinations
  must retain their canonical ID and refresh the recipe instead.
- js_ic_invalidate_shape detaches dependencies and nulls their shape/previous/
  next links. A second invalidation is usually empty, but must not assume away
  reentry/allocation/lifetime conditions without proof.

Useful diagnostic next stage: count these events in a separate C diagnostic
copy on fixed original bodies, plus cache recording and GC. Existing naked
instruction-count estimates cannot establish that this work is material.
Any fix must preserve nonreuse, exhaustion, weak prototype/address-reuse,
shared/private shape, failure and pending-exception invariants. No production
C or shape-lifecycle change is part of the decoder experiment.
