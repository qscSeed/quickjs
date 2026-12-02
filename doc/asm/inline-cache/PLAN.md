# V8-style inline caches for the generated interpreter

Current integrated stage: [sparse numeric elements](SPARSE-ELEMENTS.md).
The numeric non-fast own-descriptor coverage gap is repaired with shared checked
IR, keeping generic semantics for misses/accessors/new properties. Full original
Octane improves +1.04% ordinary / +2.51% cached versus parent `d4e4fe6`, or
+3.17% / +1.38% versus original `68a1166`, with exact test262 parity in both
native modes. The objective remains active: historical cached Typescript/Splay/
CodeLoad deficits and isolated NavierStokes -0.73% versus parent remain open.
The [dense completion investigation](ELEMENT-COMPLETION-EXPERIMENTS.md) records
two rejected candidates and real retired-instruction deltas. Neither candidate
advances production; the accepted instructions are restored exactly and stronger
alternating-representation checks are retained.
The prior [numeric-service fix](CACHED-NUMERIC-SERVICES.md) and milestones below
retain their original evidence; neither is a completion claim.

The [feedback lifetime study](FEEDBACK-LIFETIMES.md) rules out unused cold-vector
allocation as the main Typescript deficit in the measured fixed workload. Its
current active-guard experiment targets frequent queries, retains explicit
checks on special/miss routes and changes the private empty-entry contract.
Final correctness passes; performance acceptance is pending. Accepted production
remains `3012801` with the `5ac716c` runtime instructions.

The [validity-cell study](CELL-LIFETIMES.md) now separates cell allocation and
victim eviction from actual dependency invalidation. It identifies substantial
Typescript churn absent in Splay, motivating an isolated capacity experiment.
The [capacity candidate](MEGA-CAPACITY.md) passes correctness and reduces actual
Typescript allocation/instruction work. Scored performance acceptance remains
required; no runtime baseline is advanced with that diagnostic evidence.

Objective: migrate V8's inline-cache architecture into this QuickJS interpreter, preserve JavaScript semantics and ownership, and validate an actual performance benefit. This is an active implementation plan, not a completion report. The accepted baseline is `68a1166` in `../quickjs-llvm-builtins`; implementation lives on `perf/v8-inline-cache` in `quickjs-llvm-ic`. Baseline binaries and the pinned test262 corpus remain frozen in that worktree.

## Reference implementation

The local reference is `/Users/wangyimin/workspace/chromium/src/v8`, commit `cb2460b3b87a93d51cdc81e55e1cc3945873f07e`.

- `src/ic/accessor-assembler.cc:71`: TryMonomorphicCase compares the receiver's weak map against the feedback slot and loads its handler. HandlePolymorphicCase searches map/handler pairs. LoadIC_BytecodeHandler at line 3414 keeps common hits free of frame construction and sends misses to cold runtime code.
- `src/ic/ic.cc:1002`: SetCache installs monomorphic feedback, updates/recomputes matching maps, grows polymorphic feedback and transfers to a shared megamorphic cache. Recomputing a handler must not spuriously increase the number of observed receiver shapes.
- `src/ic/handler-configuration.h:28`: load handlers describe fields, elements, prototype results, accessors, missing properties and semantic fallbacks; their representation is separate from the feedback state.
- `src/ic/accessor-assembler.cc:2115`: prototype handlers validate their validity cell before using cached information.
- `src/objects/feedback-vector.h`: feedback belongs to a bytecode access site, and closures sharing bytecode share feedback. GC treatment of cached maps/objects is part of correctness.

The port uses QuickJS shapes, reference counting, atoms, prototype representation and generated handler IR. V8's C++ heap classes, tagged weak pointers, TurboFan/Sparkplug code objects and DOM/API handlers cannot be linked as a self-contained library. Their applicable invariants and transitions must be implemented against the host engine.

## Required final behavior

1. Named loads (`get_field`, `get_field2`, `get_length`), keyed loads (`get_array_el`, `get_array_el2`, `get_array_el3`), named stores and keyed stores use access-site feedback. Receiver-preserving variants retain their existing stack behavior. Method calls benefit from caching the method lookup and continue using the established JS/native call ABI.
2. Feedback supports uninitialized, monomorphic, polymorphic and megamorphic operation. Updating an existing layout/key handler does not consume another polymorphic entry. A bounded polymorphic set promotes to a shared runtime megamorphic cache, rather than discarding useful feedback and redoing generic lookup forever. Unsupported cases retain semantic fallbacks, without disguising an always-generic implementation as completed caching.
3. Handlers cover ordinary own properties, prototype properties/getters, valid missing-property results, stores to writable own properties and applicable shape transitions; keyed array/typed-array/string behavior integrates existing specialized paths. Proxies, exotic objects, accessors, primitives, variable references, autoinitialization, symbols and strict-store errors remain correct. Supported getters use the existing selected-getter continuation with the original receiver.
4. Cache guards cannot trust a bare QuickJS shape pointer: shapes can mutate in place and addresses can be reused. Introduce non-reused layout identities and cover additions, deletions, compaction, reallocations, descriptor changes and prototype changes. Prototype dependencies must invalidate cached lookups before stale slot offsets/holders can be used. Weak cache entries must not retain receivers, values, prototype objects or realms indefinitely.
5. Both stack ABIs share the same typed operations and guard/handler definitions. Hit paths use ordinary LLVM IR loads/stores, retain-before-release rules and existing dispatch. No per-bytecode C call is added. Misses and semantic/allocation helpers may cross the existing explicit C boundary. Cache mutation cannot hide arbitrary memory reads in assembly or bypass the generator's verifier/audit.
6. Preserve bytecode semantics, serialization and read-only input support. Bytecode layout may change to carry explicit feedback operands (user authorization, 2026-12-02); update branch/source mappings and version handling together. Serialized functions do not embed warmed feedback, process pointers or layout identities. A bytecode roundtrip starts with fresh runtime feedback. C fallback execution and mixed JS/native re-entry remain valid.
7. Feedback/prototype/weak-entry lifecycle and OOM behavior must be tested, including pending exceptions and failed optional allocations. Account allocations in memory reporting. No new test262 exclusions or expected errors.

## Stages and evidence

- Foundation: lazy per-bytecode feedback allocation, a checked directory of actual bytecode sites, bounded state transitions, retained atom keys, cleanup and memory accounting. Directed tests cover compiler output, closure sharing, GC, cold/warm bytecode identity, ROM bytecode, optional-allocation OOM and pending exceptions. This stage intentionally does not enable hit paths or claim speedup.
- Layout safety: introduce and test shape identities/invalidation. Verify in-place and shared-shape mutations, deletion/slot reuse/compaction, object destruction and allocation-address reuse, prototype replacement and descriptor changes before publishing executable handlers.
- Named load/store IR: wire direct guarded hits and cold feedback updates. Reuse the current data-property and selected-getter completion protocols. Establish exact hit/miss counts and emitted instruction evidence. Choose a fast site-addressing representation using measured bytecode/site density; the cold binary-search directory is not an acceptable permanent hit path. Preserve original bytecode offsets or provide a complete source/jump/serialization mapping if quickening is selected.
- Prototype and megamorphic handling: implement guarded prototype/accessor/missing handlers and a bounded shared megamorphic cache, with explicit weak invalidation and reclamation. Validate receiver shadowing, ancestor mutation and dependency destruction under GC.
- Keyed loads/stores: integrate key discrimination and dense/sparse/typed-array cases, growth, holes, prototype interceptors and detached/resizable buffers. Validate all receiver-preserving variants and store ownership/error paths.
- Acceptance: full correctness and full-suite performance against the frozen baseline; repair regressions before promoting the baseline. Record independent commits and reproducible evidence for each accepted stage. The goal remains active until all applicable stages and gates are complete.

## Correctness and performance gates

Use existing generator/ABI/object-audit checks and interpreter smoke/differential tests after each batch. Add directed engine-level tests that prove cache hits, cache invalidation and owner lifetimes, rather than tests that only happen to pass through generic fallback. Exercise C and both generated stack ABIs.

The pinned full test262 corpus is `7ab7fafa0003f73fc85c1b95d88094d33f7eb8bd`, with the unmodified upstream configuration and existing harness patch. Pristine upstream `7d1c13c`, ordinary baseline and cached baseline complete 52,644 tests with the same 19 failures, 47 exclusions and 903 skips. Compare test identities and error details, not exit codes alone. Rerun full suites after a meaningful integrated batch, and require no introduced failures or crashes.

Keep the original 21-file Octane bytecode suite and original checks/scoring. Batch smoke checks should not block implementation on a full benchmark after every edit. After an integrated batch, run serial alternating baseline/current processes, three rounds per mode, without overlapping compilation/profiling or other test suites. Use non-PGO/non-LTO builds for primary acceptance. Record official total scores, latency components, throughput components, runtime, memory and raw per-case values. Include IC-focused mono/poly/mega/prototype/getter/store workloads with exact hit/miss/work counts. Whole-suite scores must remain competitive with baseline while targeted IC work improves; investigate material regressions instead of assuming every decline is noise. Crypto initialization and GC-sensitive latency require the established caveats and isolated white-box measurements when they affect a conclusion. No padding, order files or manual code-address tuning.

## Current state

Foundation/layout safety and named own-property execution are committed. The completed named-only checkpoint `cc50979` has a full comparison against `68a1166`: [acceptance report](ACCEPTANCE-20261201.md). Its whole-Octane scores regress in both modes; keep the original accepted baseline unchanged.

Weak prototype/getter/missing-result handlers and default TypedArray length validity are now implemented and verified: [prototype checkpoint](PROTOTYPE.md). Both native modes pass 581 new directed checks, ASan engine checks and full test262 with exact upstream error parity. Isolated Gameboy improves about 1.3%/1.5% over named-only, but remains about 10.9%/14.6% below pre-IC. This is not a new whole-suite acceptance result.

Shared runtime megamorphic caching is implemented: [checkpoint and negative performance evidence](MEGAMORPHIC.md). Explicit bytecode feedback operands and compact vectors are also implemented: [feedback-vector checkpoint](FEEDBACK-VECTOR.md). Repair the measured empty-receiver layout churn and retain keyed integration, applicable store transitions and final whole-suite acceptance. The accepted baseline remains unchanged.

The added compiler-side CodeLoad regression is largely recovered by the [final bytecode writer](BYTECODE-WRITER.md). This does not replace the outstanding empty-layout, keyed/transition and whole-suite gates.

Stable identities for recreated ordinary empty layouts are implemented in a
bounded weak registry: [initial-layout checkpoint](INITIAL-LAYOUT.md). All
three execution modes retain exact upstream test262 parity. The parent-relative
isolated RayTrace gain is measured separately from whole-suite acceptance;
keyed execution and applicable store transitions remain required.

Keyed load/store execution now shares the feedback state machine and generated
prototype/getter machinery: [keyed checkpoint](KEYED.md). The original dense and
typed integer fast paths stay first. Applicable shape-transition handlers and
competitive final whole-suite performance remain required; this checkpoint does
not promote the accepted baseline.

The short fresh-key regression is repaired by one-name keyed polymorphism and
word/width-specific normalization: [changing-name checkpoint](KEYED-NAMES.md).
Targeted and whole-suite results remain separate. Applicable allocating store
transitions and final competitive performance still remain required.

Allocating named/keyed additions now have logical transition recipes and generated
publication/error/owner continuations: [transition checkpoint](TRANSITIONS.md).
This preserves intermediate-layout hits after prior objects die. The original
performance baseline remains unchanged pending integrated measurement/repairs.

Feedback addressing now reuses the constant-pool register through one canonical
heap prefix: [checkpoint](CPOOL-FEEDBACK.md). Function allocation/frame sizes are
unchanged, both ABIs pass the extended raw/layout/ROM/PGO checks, and all three
full test262 runs retain exact upstream parity. Mixed micro changes and the
full three-round parent/original comparisons are recorded; cached throughput
and material component deficits still require work before final acceptance.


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

The follow-up [compact primary experiment](HOT-PRIMARY.md) is rejected and
archived. A dense 16-byte own-field view preserves all class/shape/bounds/owner
guards and passes 200 candidate generator tests, directed fixtures, fresh
standard-handler PGO semantics and exact full upstream test262 parity in all
three modes. However, it temporarily adds 16 bytes per site to the old 64-byte
directory and grows cached named handlers. Three isolated non-PGO/non-LTO rounds
give Splay +0.108/-1.136% and EarleyBoyer -0.311/-2.623% versus retained parent
(ordinary/cached); both cached suites decline in every pair. No full Octane
candidate run follows this failed preliminary gate. All samples and the first
ordinary micro-process anomaly remain in evidence. Restore production runtime
db57c0d; do not call the temporary mirror the final compact V8-style layout or
claim a proven cache/GC cause. A future replacement should avoid permanent hot/
cold duplication while retaining all semantic and ABI proofs. Overall original-
relative performance acceptance remains open.

The subsequent [32-byte feedback replacement](COMPACT-FEEDBACK.md) is also
rejected after a full integrated batch. Mono-only counters showed that it
reached just 7.55% of Splay own hits; compressing the first polymorphic handler
increased real compact hits 101574 -> 559919 per fixed diagnostic without
growing the site. The final candidate passes 202 generator tests, directed
fixtures, 16 ASan runs, standard handler PGO semantics and exact full upstream
test262 error parity in all three modes. However, full three-round totals versus
retained are -0.724/-0.144%, throughput -0.643/-0.281%, and cached Gameboy loses
3.312% in all three pairs. Preserve ordinary candidate RegExp's 1380 and cached
parent EarleyBoyer's 5188 rather than using them to claim stable large effects.

Separate fixed-work OS counters show cached Gameboy instructions -0.433% but
cycles +0.830%; that does not attribute the entire scored loss to GC, memory
latency or placement. Peak RSS does not establish a memory win either. Restore
runtime db57c0d and preserve both replayable experimental layouts plus all
results. Retain only the independent named OOM test correction to drain the
actual one-site vector size. Next evaluate the verified local known-width
decoder experiment without dropping feedback bounds/class/key/lifetime guards;
overall performance acceptance and original-relative deficits remain open.

The [known-width feedback decoder](KNOWN-WIDTH-DECODER.md) is retained as the
next compiler stage. LDR-W's actual zero extension is expressed through a
complete-register asm result with the full unsigned-word range, then truncated
to the existing typed i32 operand. Scalar atoms keep their original GPR32
lowering. Each ordinary/cached named load/store kernel loses one move; the
other 996 cached-build functions have identical normalized sequences/local
targets. Layout, C core and all runtime bounds/class/key/owner guards remain.

All 200 generator tests, 258 directed decoder checks per native mode, four
ASan runs, both standard handler PGO pipelines/profile-use boundary fixtures,
bytecode identity and full exact upstream test262 parity pass. Sixteen calibrated
event cases and twelve fixed-work inventories measure about 45.05m/161.53m
eligible moves in Gameboy/Typescript, rather than inferring all handler edges
from asm-unreachable profiles. Full three-round totals versus parent are
+0.519/+0.104%, throughput +0.269/+0.062%; cached aggregate throughput is
essentially flat. Fixed-work Gameboy instructions fall about 0.78% in both
ABIs while cycles are flat; cached Typescript instructions/cycles fall about
0.63/0.13%. Do not claim proportional time savings from fewer moves.

The original accepted baseline stays 68a1166. Current cached original-relative
Gameboy/Typescript/Splay deficits remain approximately 4.58/5.11/5.03%; complete
IC performance acceptance is still open. Preserve all source/score/count/audit
evidence, and continue diagnosing those costs without dropping guards or tuning
code positions by hand.
