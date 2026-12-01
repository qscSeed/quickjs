The x27 feedback prefix is implemented; current measurements must finish before
acceptance. Micro read changes are mixed, and cached empty/constant controls
also regress; do not attribute the mixed results to removed loads alone.
No manual code-address changes are authorized/needed.

A grounded next candidate, if performance remains inadequate, is the own-field
class check. QuickJS JS_GetPropertyInternal first searches physical own slots,
and JS_SetPropertyInternal first handles normal writable own slots; the previous
IR hash path likewise does not guard the receiver class for these cases.
With a nonzero, exact layout identity and a LOAD_FIELD/STORE_FIELD descriptor,
class may be redundant for physical own-slot operations. It is still required
for non-own/special/intrinsic/transition handlers and for shared-cache hashing.
Current probe always loads object.class and forms class|kind<<16 before the own
fast branch. Investigate a handler-kind-only own branch and move class matching
to the non-own branch; this is NOT implemented or proven yet. Do not loosen the
general verifier or apply the exception to special handlers. Prove it using two
classes sharing the exact physical shape, including an exotic class with get
traps, then remove lookup buckets during actual hits; nonextensible own-store
controls should prevent a fallback from accidentally adding a property. Retain
mutation, kind, key, zero-ID, prototype and owner proofs and exact test262 parity.
Consider metadata fast_guard redundancy only after the behavioral proof; retain
frozen images for a separate measured batch.
