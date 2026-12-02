# Compact feedback replacement (rejected)

Rejected candidate after `2cbb439`; production runtime is restored to
`db57c0d`. Accepted original performance baseline remains `68a1166`. This
experiment replaces the common 64-byte site, unlike the rejected additional
[16-byte mirror](HOT-PRIMARY.md). Both experimental source patches and all
results are preserved in [evidence](evidence/compact-feedback/validation.json).
The complete IC performance objective remains open.

## Representation

The pinned V8 reference (`cb2460b3b87a93d51cdc81e55e1cc3945873f07e`) uses adjacent
map/handler feedback words in `AccessorAssembler::TryMonomorphicCase`, and
decodes scalar Smi handlers separately from richer handler data in
`HandleLoadICSmiHandlerCase`. The host implementation keeps QuickJS's logical
shape identities, retained atoms and weak validity cells rather than copying
V8 heap-object or garbage-collector representations.

Each site is now 32 bytes:

| Offset | Data |
|---:|---|
| 0 | Non-reused logical shape identity |
| 8 | Encoded own-field word, or an odd rich-handler marker |
| 16 | Borrowed named atom/descriptor flags for inline mono, or owned rich-data pointer |
| 24 | Canonical bytecode PC offset (u32) |
| 28–31 | Opcode, access kind, feedback state, handler count |

An own-field word is `property_index << 32 | (canonical_fast_guard << 1)`.
The canonical guard is `class_id | handler_kind << 16`; its low bit is always
zero after shifting. The original class/kind check therefore rejects an odd
rich marker without adding a tag branch to the common hit. All 32 property-index
bits and all 16 class bits remain available. Descriptor flags are preserved
separately; they are not mistaken for guard bits.

Named own monomorphic sites allocate no handler and retain no extra atom.
Other monomorphic sites own one separately allocated 32-byte JSICHandler.
Polymorphic sites own the existing bounded handler array and can still encode
their first named own-field handler in the two hot words. The array owns its
key/cell references; the compressed primary contributes no additional owner.
The canonical named key is then read from array entry zero, so the same eight
cold bytes can hold its pointer instead of another atom/flags copy. Named
publication refuses a different key. Clear/promotion restores the borrowed key
before releasing the old array; keyed sites continue to own dynamic keys in
rich handlers and keep their exact normalized-key guards.

Generic/uninitialized/megamorphic sites have zero hot identity/word. Shared
megamorphic storage and its namespaces, weak dependencies, transition recipes,
original lookup and exception semantics remain in place. Private generated ABI
changes to 11; bytecode serialization stays V6 with the same canonical u32 site
indices. Vector allocation changes from `24 + 64*N` to `24 + 32*N`, plus lazy
rich storage. This halves the directory, not total engine memory; monomorphic
rich sites add an allocation and allocator overhead must be measured separately.

## Compiler and lifetime proof

`ic_compact_slot` requires the original receiver, nonzero shape, live/bounded
feedback site, exact shape/class/kind comparisons and that site's guarded field
word. The backend extracts its index and uses ordinary LLVM property loads and
the existing retain/store completion. Both stack ABIs share this typed program.

`ic_rich_handlers` can load the separate pointer only under the exact site's
odd-word guard or a true dominating POLYMORPHIC state guard. A polymorphic
pointer remains valid even when its primary word is an even compact field word.
Pointer provenance, slot/handler stride, original key, weak validity, receiver
root and ownership checks remain active. Mutation tests reject forged words,
missing shape/class/kind/tag/state/bounds checks and changed receivers/strides.
No reserved register, assembly memory operation or per-bytecode C call is added.

Publication is cold, uses `js_malloc_rt` without a JS/GC callback, copies aliased
sources before clearing their owners and canonicalizes packed guards. Clearing
zeros hot words and invalidates state before releasing rich storage. Optional
rich/cell/poly/shared allocation failures preserve a pending exception and
disable the optimization safely. The memory-usage visitor now includes lazy
mono storage and continues to apportion shared validity cells by reference count.

## First replacement experiment

The first 32-byte replacement compressed monomorphic own sites only. It passed
201 generator tests, all three full pinned test262 modes with exact upstream
error bytes (19/52644, 47 excluded, 903 skipped), directed IC/ownership/raw tests,
16 ASan runs, fresh standard-handler PGO semantics and byte-identical suite
serialization. These results belong to that frozen first experiment, not an
unverified claim about a later modification.

Three rotating isolated non-PGO/non-LTO rounds versus the retained parent gave:

| Suite | Ordinary score change | Cached score change |
|---|---:|---:|
| Splay throughput | -0.613% | +0.214% |
| EarleyBoyer | +1.461% | -2.060% |

All samples are retained; this is not a promoted baseline. An unscored, separately
calibrated inventory includes setup and exactly two original body iterations,
not a timed-region CPU profile. Named own-hit counts match in both ABIs:

| Suite | Compact mono | Rich primary | Other poly | Shared |
|---|---:|---:|---:|---:|
| Splay | 101574 | 458345 | 785902 | 52 |
| EarleyBoyer | 3661134 | 1 | 271 | 52 |

The mono-only design accelerated just 7.55% of Splay own hits. Encoding the first
polymorphic own handler is a concrete coverage improvement at the same 32-byte
stride. It does not explain EarleyBoyer's cached regression, whose loads were
already almost entirely compact. Investigate that result separately rather
than attributing both suites to polymorphism, GC or code placement without
measurements. The first experiment's sources/binaries/results remain frozen in
`.obj-ic-compact-v1` and `.obj-ic-compact-v1-counts`.

The updated poly-primary representation passes 202 generator tests, the full
directed suites in both native modes and the applicable C controls. Its compact
fixture passes 280 checks per native ABI and 246 in C, including canonical-key
rejection, alias-safe replacement and separately exhausted rich-allocation OOM.
It invalidates the rich first shape and disables ordinary hash lookup while
proving real compressed primary hits in both mono and poly load/store modes.

Sixteen ASan runs cover compact feedback, weak prototypes, transitions and keyed
access in both ABIs, with default and disabled quarantine. Generated native
loads themselves are not ASan-instrumented. Fresh standard handler PGO
instrument/train/merge/use semantics pass. All 21 regenerated suite bytecodes
remain identical in both modes. Full pinned test262 again has exact upstream
error bytes in ordinary, cached and C modes: 19/52644, 47 excluded, 903 skipped.
No exclusions or expected failures change.

Separate explicit-counter builds pass unchanged native/frame/CFI/object audits
with zero normal calls and all 16 known-event calibrations, including exactly
500 compressed primary hits for the alternating two-layout case. Four unscored
fixed-work inventories observe 559919 Splay and 3661135 EarleyBoyer compact
named hits in each ABI. Setup plus two original body runs are included; these
are not CPU profiles or speedup estimates. The first-poly-primary change
therefore reaches real additional Splay work without adding a byte to the site.

## Integrated performance gate

All 18 full scored processes finish serially on AC without a sleep/wake event
or overlapping builds/tests/profiles. Three rotating rounds preserve the
original 21 inputs, checks and scoring, non-PGO/non-LTO builds and source hashes.
Scores below are geometric means; every raw sample remains in evidence.

| Version | Ordinary samples | Mean | Cached samples | Mean |
|---|---|---:|---|---:|
| Original 68a1166 | 7892 / 8251 / 8358 | 8164.55 | 8935 / 8915 / 9029 | 8959.53 |
| Retained db57c0d | 8478 / 8462 / 8509 | 8482.98 | 8942 / 8995 / 8848 | 8928.13 |
| Candidate, rejected | 8457 / 8374 / 8434 | 8421.59 | 8945 / 8856 / 8945 | 8915.23 |

| Candidate versus retained | Ordinary | Cached |
|---|---:|---:|
| Official total | -0.724% | -0.144% |
| Throughput excluding latency | -0.643% | -0.281% |
| Richards | -1.417% | -1.741% |
| DeltaBlue | +0.162% | -2.859% |
| Crypto | +0.001% | -0.005% |
| RayTrace | +0.170% | -1.188% |
| EarleyBoyer | +0.425% | +6.280%* |
| RegExp | -7.491%* | -0.878% |
| Splay throughput | +0.299% | +0.387% |
| SplayLatency | -2.836% | +1.639% |
| NavierStokes | -0.476% | +0.687% |
| PdfJS | -1.253% | -1.062% |
| Mandreel | +0.301% | +0.790% |
| MandreelLatency | +0.192% | +0.215% |
| Gameboy | -0.527% | -3.312% |
| CodeLoad | -0.400% | -0.899% |
| Box2D | +0.599% | +0.218% |
| zlib | +0.308% | +0.239% |
| Typescript | -0.062% | -0.550% |

*Ordinary candidate RegExp is 1710/1697/1380 against retained
1722/1731/1697. Cached retained EarleyBoyer is 6183/6217/5188 against candidate
6226/6184/6218. The low samples affect those aggregates; neither percentage is
a stable isolated improvement/regression estimate. Original ordinary Splay is
6984/10423/10472, which also inflates original-relative candidate throughput
there to +11.63%. Preserve all of them without selective exclusion or an
unverified GC explanation.

Gameboy declines in every same-round pair: ordinary -0.398/-0.730/-0.451%,
cached -3.597/-3.680/-2.655%. Do not call that cached loss noise on the strength
of unrelated unstable rows. Relative to the original, candidate totals are
+3.148/-0.494%, but cached Gameboy/Typescript remain -8.172/-6.115%. This does
not repair the outstanding original-relative performance deficits.

The smaller nominal directory does not establish a process-memory improvement.
Median peak RSS is retained 661.656 MiB -> candidate 671.391 MiB ordinary,
669.266 -> 669.359 MiB cached. Allocator overhead and the shared runtime's
allocation/collection history need separate attribution.

## Fixed-work white-box checks and rejection

After scored timing, independent uninstrumented drivers load the same 21
bytecodes and execute exactly two original body iterations per selected suite.
Three rotating rounds report whole-process OS retired instructions and cycles,
including setup. These are diagnostics, not official Octane scores or
per-handler/cache-miss measurements. No other measurement work overlaps them.

| Suite | Ordinary instructions | Cached instructions | Ordinary cycles | Cached cycles |
|---|---:|---:|---:|---:|
| Splay | +0.147% | +0.144% | +0.390% | +0.095% |
| EarleyBoyer | +0.510% | +0.169% | -0.502% | +0.647% |
| Gameboy | -0.460% | -0.433% | +0.276% | +0.830% |
| Typescript | -0.500% | -0.277% | -0.408% | +0.509% |

Thus even fewer retired instructions do not prove lower cycle cost. Cached
Gameboy retains a smaller fixed-work cycle loss; this does not account for
its entire full-suite score loss. The richer representation adds dependent
loads to special-handler paths and changes allocation behavior; those are real
implementation costs, but these aggregate counters do not isolate their causal
shares. Do not claim a proven GC or code-position cause, or manually tune code
addresses. The Splay primary coverage gain also does not become a demonstrated
integrated throughput benefit.

Reject the candidate and restore the retained runtime. Its extra complexity
does not establish a useful performance win. Preserve both experimental patches,
exact patch-replay/source hashes, the first fixture/setup failures, all 3-round
samples, full upstream error bytes, calibration/native audits and compiler/ASan/
PGO logs. Runtime restoration is checked by regenerated IR/object/assembly bytes
matching the frozen parent and the retained generator/feedback fixtures.

Retain one independent test correction: `test_ic_named.c` exhausted an obsolete
allocation size that included a removed PC directory. Drain the actual
`sizeof(JSFeedbackVector) + sizeof(JSICFeedbackSlot)` one-site allocation class.
The checks still require a disabled cache, the original pending exception and
no repeated allocation attempts; no runtime code or expectations change. Native
and ASan named fixtures validate that correction separately after restoration.

A local follow-up decoder experiment, not present in any scored binary, shows
that a truthful 32-bit range on a 64-bit LDR-W asm result lets LLVM remove a
zero-extension move. See the archived decoder notes. It is a possible next
small compiler stage, not a measured improvement or permission to remove runtime
feedback bounds: the current reader does not prove every branch target is an
instruction boundary. The full IC goal and its original baseline remain open.
