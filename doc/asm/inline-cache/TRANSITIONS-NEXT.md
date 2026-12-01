Historical implementation constraints: the implementation and directed proof now
live in [TRANSITIONS.md](TRANSITIONS.md). Final performance acceptance remains open.

# Constraints for the remaining store-transition stage

Allocating ordinary-object additions now use the transition path described in
TRANSITIONS.md. These implementation constraints remain relevant to subsequent
changes; full performance acceptance is a separate gate.

The existing `add_property` in `quickjs.c` already isolates shape lookup/cloning,
property-buffer growth and shape assignment after semantic eligibility is known.
It invalidates the source shape before assigning a reused hashed destination.
A transition helper may reuse that allocation primitive after verified guards,
instead of repeating generic property/prototype lookup. A new-property operation
already crosses C today; allocation helpers must not add an unconditional C call
to ordinary writable-own hits or numeric dense/typed hits.

A raw weak destination-shape cache is insufficient as the only implementation.
Intermediate shapes can be mutated in place or freed as a constructor adds its
next property; QuickJS does not have V8's map back-pointer chain keeping each
intermediate map alive. Test repeated construction after all preceding instances
and intermediate shapes die. Do not accept an implementation that only hits when
a previous object happens to keep the destination shape alive.

A candidate is a handler-owned logical transition recipe with weak prototype
validity dependencies. Source layout ID, class, key and default data-property
attributes identify the resulting layout. A scalar logical destination ID can
outlive a physical intermediate shape without retaining a prototype/object.
If canonical identities are used, preserve the existing rule: a repeated ID may
mean only the identical own layout and identical live prototype; every real
structural mutation still invalidates dependencies before changing shapes.

Do not blindly overwrite a live shared destination's identity with a different
site-local recipe ID. A possible policy is to adopt the live destination's ID
when it is shared, and canonicalize only a newly private representation; verify
convergence and invalidation rather than assuming it. A global transition table
is another option, but bounded eviction while old handlers still exist must not
cause ABA or identity oscillation. Non-reused tokens and exact guards remain
necessary. These alternatives require real tests and measurement.

Eligibility must cover extensibility independently of shape ID (the ordinary
object flag is bit 1 at `JS_ASM_OBJECT_FLAGS`), own-property absence, compatible
prototype data/missing semantics and ordinary class behavior. Prototype setters,
readonly ancestors, proxies/exotics and unsupported indexed behavior retain
correct semantic fallbacks. Watch all relevant prototype links and descriptor
changes. A successful slow store can establish a recipe only after proving the
source/destination relation; user conversion must not be repeated, and arbitrary
C callbacks/re-entry cannot leave borrowed metadata dangling.

Keep owner rules explicit across the allocation boundary. The value stays owned
on the VM stack until publication; cached named-store inputs must be materialized
before a borrowing C helper clobbers incoming registers. Keyed inputs are already
materialized by keyed entry. Failed allocation must leave the correct owners for
exception cleanup and preserve a pending exception through optional cache work.
A newly allocated slot must be initialized safely before any observer/GC; direct
publication precedes operand release. Retain metadata or copy necessary scalars
before helpers that could invalidate/evict it, and never keep a borrowed cache
entry pointer across a callback.

Required evidence includes actual transition-hit/miss counts, named/keyed stores,
both stack ABIs, transient constructor chains, existing-live destinations,
prototype setters/readonly/mutations, preventExtensions/seal/freeze, key conversion
order, OOM, GC/weak lifetimes, strict failures and re-entry. Retain codegen/CFI and
standard-profile checks. Batch smoke checks first; run integrated non-PGO Octane
and exact pinned test262 parity before final acceptance. The original accepted
performance baseline remains `68a1166`.
