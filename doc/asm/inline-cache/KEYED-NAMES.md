# Key normalization and changing-name repair

Parent: `6f15f71`. The accepted original baseline remains `68a1166`.
This batch repairs measured keyed costs and the keyed feedback lattice. It does
not implement allocating store transitions or declare whole-goal acceptance.

## Measured cause, separated from the string-comparison hypothesis

The parent regressed freshly concatenated eight-character keys by about 15.5%
versus the frozen initial-layout runtime (`09cf854`). The first hypothesis was
its scalar string comparison versus the C atom path's narrow-string `memcmp`.
An isolated word-comparison variant showed that was insufficient for short keys:
three rounds changed the original 8-character micro by only −1.06%/−0.73%, with
nonuniform control changes. The expanded length experiment finds a real benefit
for longer keys: word comparisons reduce 16/32/64-character ASCII elapsed time
by about 11–21%, and 32-character wide keys by about 14–15%, versus the parent.

The larger short-key cost was the feedback policy. The parent put distinct
`(layout, key)` pairs in its four-element polymorphic list. Four dynamic names
on one receiver thus repeatedly searched a list even after warming.

The local V8 reference `cb2460b3b87a93d51cdc81e55e1cc3945873f07e` distinguishes
name changes from layout polymorphism. In `src/ic/ic.cc:732`,
`IC::UpdatePolymorphicIC` rejects a changed name for keyed feedback outside
handler recomputation; `IC::SetCache` then transitions to megamorphic handling.
`UpdateOneMapManyNamesIC` explicitly notes that ordinary JS objects favor the
generic stub; its specialized one-map/many-names feedback is for Wasm objects.
This port uses its existing shared load/store cache rather than V8's builtin
objects, but preserves the one-name invariant for keyed polymorphism.

An actual runtime diagnostic, separate from timing, observes:

| Workload | Before changing-name repair | After repair |
|---|---|---|
| Literal eight-character key, four names | polymorphic, count 4 | megamorphic, count 0 |
| Parameter prefix, eight-character key, four names | polymorphic, count 4 | megamorphic, count 0 |
| Same parameter function later receives longer names | megamorphic, count 0 | megamorphic, count 0 |

Both ordinary and cached modes produce these states. This also explains the
controlled experiment: changing the policy speeds up the short cases by about
18–23% versus the otherwise identical word/hash variant, while later long-key
cases, already megamorphic in both versions, change little. The diagnostic
uses a zero clock and reduced iteration count; its output is state evidence,
not performance evidence. Frozen old/new C sources and executable recipes are
kept separately from release timing artifacts.

## Implementation

- Same-width equality compares complete 8-byte words only when the remaining
  logical code-unit length covers the whole word, then checks scalar tails.
  This works for both 8-bit and 16-bit strings. Mixed-width comparison retains
  exact code-unit widening. Loads use alignment 1; no allocator slack or C
  `memcmp` call is assumed.
- Flat-string hashing has separate 8-bit and 16-bit loops, sharing one generator
  method. It eliminates per-character dynamic shifts/masks. The isolated width
  variant has small long-key gains; it is not credited with fixing the short-key
  regression. Numeric-key parsing and spelling boundaries retain their rules.
- A keyed site retains polymorphism for one name across distinct layouts. On a
  name change, mono/poly entries transfer to the shared cache before old owners
  are cleared. Same-name replacement does not consume another entry. Named-site
  policy and the ordinary named-property IR path remain unchanged.
- Shared-cache allocation failure clears the old metadata, selects the existing
  generic fallback and preserves the exact pending exception. Load/store cache
  namespaces, weak validity cells and retained key ownership are preserved.

No register convention, frame layout, bytecode version, GC threshold or compiler
flag changes. The four normalization/probe stages remain no-call LLVM IR tail
continuations. Existing destruction bridges still handle actual last-owner
cleanup; there is no new unconditional per-bytecode C call.

## Correctness

Final ordinary/cached fixtures pass 2,966 keyed checks; C passes 2,481. New checks
place borrowed flat-string storage immediately before a `PROT_NONE` page and
force every atom into one bucket. They exercise both encodings, mixed encodings,
full words, tails and unequal first/middle/last units. The fixture retains the
last reference to its mapping, verifies it is not interned or retained in
feedback, then unmaps it. Canonical names differ across encoding cases so
interning cannot silently substitute an earlier narrow atom.

Other additions prove same-name four-layout polymorphism, promotion from a
partially filled polymorphic site on a new name, transfer of old/new load/store
entries, actual hash-lookup bypass, and optional allocation failure with exact
exception/key-owner preservation. Ordinary store probes use nonextensible
objects, preventing a fallback from silently adding a hidden duplicate property.
The feedback cleanup test explicitly checks shared-cache keys outlive bytecode
and lose their final cache owner when the runtime table is freed.

Existing checks pass: 132 feedback, 577 shared-cache, 582 prototype, 235 getter
and 421 ownership checks per native mode. All 193 generator tests pass, including
Mach-O/ELF, ordinary/cached and standard PGO instrumentation. Native ASan engine
fixtures pass with default and disabled quarantine; generated IR machine code is
not ASan-instrumented, so the hardware guard-page test is a separate boundary
check. Real standard profile generation/merge/use with fresh-key execution also
passes fixed-frame audits and semantic checks.

C/plain/cached full test262 retain exactly 19/52,644 errors, 47 exclusions and
903 skips. Error records match pinned pristine upstream byte-for-byte. All 21
Octane bytecodes regenerate byte-identically in both native modes. No new
expected errors or exclusions are introduced.

## Targeted timing

Three serial rounds, non-PGO/non-LTO, with all samples retained. The labels in
`evidence/keyed-names/names-fresh/` mean:

- `original`: frozen **initial-layout `09cf854`**, before keyed execution; this
  is not the accepted pre-IC `68a1166` whole-suite baseline.
- `keyed`: frozen `6f15f71`.
- `width`: word comparison plus width-specific hashing, original keyed policy.
- `names`: the final variant adding the changing-name policy.

| Workload | Final vs `6f15f71`, plain/cached elapsed | Final vs `09cf854`, plain/cached elapsed |
|---|---:|---:|
| Literal 8-char fresh key | −20.30% / −23.74% | −7.92% / −10.67% |
| Parameter 8-char fresh key | −23.56% / −27.29% | −11.07% / −12.74% |
| 16-char ASCII | −11.07% / −14.25% | −18.10% / −18.56% |
| 32-char ASCII | −15.98% / −17.23% | −21.89% / −24.51% |
| 64-char ASCII | −23.85% / −23.98% | −15.85% / −16.74% |
| 8-char wide | −7.00% / −6.88% | −11.69% / −13.16% |
| 32-char wide | −16.20% / −16.55% | −18.67% / −19.83% |

The short-key regression is recovered in these workloads. Canonical and JS-call
controls are recorded too; they are not assumed free. This does not prove
whole-suite acceptance. Full original Octane results follow after the integrated
batch finishes.

## Full original Octane, three rounds

| Mode | Original `68a1166` scores | Current scores | Total geometric mean change | Throughput change |
|---|---|---|---:|---:|
| plain | 8213 / 8321 / 8282 | 8191 / 8163 / 8185 | -1.11% | -1.15% |
| tos | 8989 / 8928 / 8924 | 8589 / 8525 / 8602 | -4.19% | -4.10% |

Total geometric means are 8271.88 → 8179.66 and 8946.95 → 8571.93.
This batch therefore **does not pass whole-suite acceptance**. All original
checks and scoring are unchanged; all 12 samples load 21 bytecode files with
no source fallback. No sample is excluded. Results from the preceding timing
batch are not pooled or treated as an incremental comparison.

| Component | Plain vs original | Cached vs original |
|---|---:|---:|
| PdfJS | +0.57% | -1.81% |
| Crypto | -3.30% | -4.61% |
| Typescript | -9.17% | -13.08% |
| Gameboy | -5.44% | -9.18% |
| RayTrace | -11.74% | -17.93% |
| CodeLoad | -3.24% | -2.48% |
| Splay | -7.13% | -9.64% |
| SplayLatency | -0.17% | -9.16% |

## Incremental isolated checks against `6f15f71`

These are a separate serial three-round experiment, not a replacement for
full-suite acceptance. They compare the parent and final batch directly using
identical version-6 inputs. They do not compare to pre-IC `68a1166`.

| Isolated suite | Plain score change | Cached score change |
|---|---:|---:|
| Gameboy | -0.06% | -0.77% |
| Typescript | +0.46% | +0.29% |
| CodeLoad | +0.68% | +0.17% |

The cached Gameboy −0.77% remains an unresolved incremental regression,
not dismissed as noise or automatically attributed to code placement. Full
RayTrace and Typescript gaps against the original also remain. Prioritize
the required allocating store transitions and quantify stable-layout misses
and feedback-addressing cost; keep the full objective and original baseline.

Reproduction scripts, binary/source hashes, all raw samples, guard-page and
ASan results, exact test262 records and old/new state diagnostics are preserved
in `evidence/keyed-names/`.
