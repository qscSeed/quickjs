# Exact own-data handler kinds

Rejected performance experiment after `a6d435a`. The accepted original remains `68a1166` until the
integrated performance gate passes. Frozen candidate images are
`.obj-ic-own-kind`; the parent `.obj-ic-prefix` is immutable.

## Why a class load is redundant only here

`JS_GetPropertyInternal` finds physical own properties before consulting exotic
class hooks. An ordinary descriptor returns the current retained slot value.
`JS_SetPropertyInternal` similarly updates an ordinary writable, non-length own
data slot before exotic/prototype handling. Extensibility is irrelevant to an
existing writable slot. The prior IR hash lookup follows the same rule.

A nonzero layout ID proves ordered own descriptor names, flags, property indexes
and prototype identity. QuickJS can share the SAME physical JSShape between
classes. Unlike QuickJS shapes, V8 maps also contain instance_type (pinned
`src/objects/map.tq:82`); blindly treating these representations as equivalent
would be incorrect. This candidate relies on the actual QuickJS property order.

The exact LOAD_FIELD/STORE_FIELD kind distinguishes physical ordinary slots from
getset/varref/autoinit/array-length descriptors and non-own handlers. Consequently,
layout equality + the appropriate field kind (+ exact normalized key for keyed
or shared lookup) suffice for this particular slot operation across classes.

The generated probe checks handler.kind first. It reads object.class only on
the other-handler branch. Prototype, missing, getter, intrinsic and allocating
transition continuations keep class guards, validity cells, extensibility and
ordinary-object restrictions where applicable. Shared-cache hashing continues
to include class: a different bucket may conservatively miss; a collision can
safely reuse an ordinary physical slot but cannot reuse a special handler.
No register, frame, vector, bytecode, object or handler layout changes. The old
packed fast_guard word remains published for compatibility during this isolated
experiment; own hits no longer read it. No new per-hit C call.

The verifier grants the class exception only to exact LOAD_FIELD/STORE_FIELD
slot operations with the corresponding proven kind. Transition and special
continuations cannot claim the exception. Tests remove layout/kind/class guards,
substitute store/prototype kinds for a load, and exercise the existing weak,
owner, normalized-key, liveness and bounds proofs.

## Directed correctness

The archived candidate `tests/test_ic_own_class.c` passes 187 checks in each native ABI and 167 in C.
It registers a custom exotic class with get/set traps and builds ordinary and
custom objects sharing the exact physical shape and live prototype. C proves
that the physical slot precedes both hooks. A strict store to a nonextensible
receiver proves that a missing-slot fallback cannot hide a failed IC hit.

For each named/keyed read/write combination, warm the ordinary receiver, then
temporarily zero its shared shape hash bucket while using the custom receiver.
Restore the bucket immediately after the call, before checks or further JS work.
The current result and cold-miss counters prove a real cross-class primary hit.
The parent native image fails this assertion by returning the get trap sentinel;
C, which retains its real bucket, succeeds. Live descriptor replacement with a
getter or readonly slot then verifies invalidation and strict exceptions.

An equal empty shape must not reuse a plain missing-property handler on an
exotic receiver. The separate directed checks verify its trap. Shared primary
hash collisions likewise retain this class-sensitive behavior: the megamorphic
fixture explicitly promotes a real plain missing handler into the colliding
bucket, then observes the exotic trap on the same physical shape.

The first native shared-cache run stops at an old assertion requiring a cold
miss for every changed class. That assertion describes the old guard policy,
not a JavaScript result failure. The candidate fixture changes that count only
for proven physical own slots and adds the colliding exotic missing-handler
oracle. Continued logs pass all 606 shared-cache checks. The retained fixture
restores the parent's original own-class miss assertion.

All 198 generator tests pass, including Mach-O/ELF audits and standard-profile
instrumentation. A fresh standard generate/train/merge/use workload passes.
Both native ASan fixtures pass with default and disabled quarantine; generated
handlers are separately audited and are not ASan-instrumented.

All three complete pinned test262 modes match the upstream error bytes exactly:
19/52644 errors, 47 excluded, 903 skipped. No exclusions or expected errors are
changed. Named/keyed, vector/reader, initial IDs, weak prototypes, transitions,
megamorphic, getter and refcount tests pass. Both native modes pass all 27092
raw-bytecode checks. All 21 regenerated benchmark inputs are byte-identical to
the prefix/vector stage.

## Machine-code check

Use declared function bounds, including all local exit blocks. In the cached
image, get_field shrinks 213 → 209 instructions and put_field 381 → 369.
The primary own path has no object.class load; the first such load is on the
special-handler branch. call2, return, native frame-return, get_arg0 and
get_var_ref0 retain identical normalized instruction sequences and local targets.
External relocation targets remain independently audited. No manual code
padding, ordering or address tuning is used.

## Performance gate

All 18 original-suite runs are valid, with 21 bytecode inputs and zero source
file loads, three serial rounds of original/parent/candidate in both ABIs.
There is no concurrent build, profile or test workload. Original suite scoring
and both latency components are retained. AC power and thermal/process snapshots
are recorded; no thermal warning was reported. All samples remain in evidence.
The C core objects are byte-identical to the parent in all three modes.

| Image | Ordinary samples | Ordinary geometric mean | Cached samples | Cached geometric mean |
|---|---|---:|---|---:|

| Original 68a1166 | 8312, 8222, 8229 | 8254.23 | 9016, 8898, 8867 | 8926.77 |
| Parent a6d435a, retained | 8491, 8430, 8347 | 8422.46 | 8941, 8856, 8921 | 8905.93 |
| Kind-only candidate, rejected | 8498, 8452, 8380 | 8443.19 | 8912, 8797, 8951 | 8886.43 |

| Candidate change | Ordinary vs parent | Cached vs parent | Ordinary vs original | Cached vs original |
|---|---:|---:|---:|---:|
| Official total | +0.25% | -0.22% | +2.29% | -0.45% |
| Throughput, excluding two latency scores | +0.17% | +0.08% | +2.67% | +0.19% |
| Gameboy | +1.25% | -0.12% | -0.76% | -4.67% |
| Typescript | +1.09% | +0.26% | -1.08% | -5.64% |
| CodeLoad | -0.31% | -0.15% | -5.16% | -4.31% |
| RegExp | -0.54% | -1.26% | -1.72% | -1.95% |
| SplayLatency | +2.28% | -4.56% | +0.91% | -9.57% |

The ordinary gain is small but consistently positive in the three total-score
pairs (+0.08/+0.26/+0.40%). Cached totals change −0.32/−0.67/+0.34%; throughput
is only +0.08% overall. Cached RegExp changes −0.30/−2.81/−0.65% in every pair.
SplayLatency is not discarded, but it is also not used to explain every deficit.
One original cached RayTrace sample is lower; keep it rather than selectively
replacing or excluding it. The full raw matrix permits separate interpretation.

Fixed-work micro elapsed changes below use three fresh-process rounds per
image, 8 million iterations and 100,000 warmup iterations per case. Positive
values mean slower, unlike the score table above.

| Micro elapsed change | Ordinary | Cached |
|---|---:|---:|
| mono | +1.79% | +6.86% |
| poly | -0.13% | +2.96% |
| mega | +0.72% | +3.43% |
| keyed | -2.55% | -3.24% |
| prototype | -0.31% | +0.91% |
| store | +0.14% | -1.96% |
| keyed_store | -1.75% | -1.62% |
| empty_call | +0.67% | +1.14% |
| constant | -1.84% | +6.68% |

The cached constant control also regresses +6.68%, so these timings do not prove
that the class-load removal itself accounts for the whole mono regression.
Call/return instruction sequences are unchanged; address/frontend/scheduling
causes remain unproven. Do not fix this by manually padding or ordering code.
The mixed controls and small integrated gains do not establish a safe overall
performance benefit. **Revert the candidate runtime and verifier changes in
both ABIs**, retaining the parent and the original accepted baseline.

## Retained work and reproduction

Only directed semantic/guard tests and this evidence remain in production.
The retained own-class fixture warms each class before bucket ablation, in line
with the production class-sensitive guards. It continues to prove physical-slot
precedence over exotic hooks, writable nonextensible slots, actual named/keyed
hits and descriptor invalidation. The shared-table missing-handler/exotic-class
collision test remains, with the parent's required cold own-class miss count.
Retained fixtures pass 215 own-class checks in each native ABI and 187 in C,
plus 606 shared-cache checks in each native ABI. Regenerated handler IR, object
bytes and generated assembly include are byte-identical to the parent for both
ABIs. Production runtime/compiler sources are unchanged; the parent's full
correctness/performance evidence continues to apply.

[evidence/own-field-kind/candidate.patch](evidence/own-field-kind/candidate.patch)
reconstructs the complete rejected implementation and original directed fixture
on top of `a6d435a` using `git apply --unidiff-zero candidate.patch`.
Its application is checked in an isolated copy against every archived source.
Candidate source copies, hashes, build/test commands, standard
profile checks, 18 scored logs, micros and full-function disassemblies are stored
alongside it. `validation.json` describes that candidate, not the retained tree;
`retained-results.json` and `retained-validation.json` describe the final state.
Do not overwrite `.obj-ic-own-kind` with the retained binaries.

The overall IC objective is still active. Material original-relative cached
Gameboy/Typescript/CodeLoad deficits persist. Next obtain precise actual probe
entry/own/special/poly/mega/fallback counts on fixed-work Gameboy/Typescript and
controls before another probe rewrite. Explicit LLVM instrumentation counters
can count those blocks without relying on inferred function-entry counts across
asm `unreachable` exits; validate them against known event counts first. Keep
such diagnostic instrumentation separate from scored release images. Investigate
cold CodeLoad work separately. Do not promote a baseline from a shorter source
or a near-zero total-score change.
