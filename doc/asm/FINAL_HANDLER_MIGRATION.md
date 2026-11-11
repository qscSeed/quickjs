# Final handler migration

Start from accepted215 (`4f7f642`), retaining repaired stack maps, split bytecode
branches, private call dispatch and binding ABI. C runtime/ABI sources stay
unchanged. Ordinary and cached handlers share their operation descriptions.

| Count | Batch | Correctness | Performance gate |
|---:|---|---|---|
| 215 | starting baseline | 97 compiler checks,14200 raw per mode | retained non-PGO control |
| 217 | writable own fields and dense-array stores |103 compiler checks,14292 raw per mode | next multi-batch checkpoint |

The heap store installs the moved value before releasing the replaced owner.
New directed cases cover field/array stores, cached predecessors, aliasing, exact
reference counts and finalizers that inspect the installed value and cached cell.
Fresh array initialization requires the append edge itself to dominate the store
and an index+1 count update, so an existing slot cannot silently lose its owner.
The first native smoke caught a test-fixture property/shape pointer mix-up; the
fixture was corrected and both modes pass. No new semantic C call is introduced.

Each small source batch receives correctness smoke. Performance is measured
serially at coverage checkpoints, preserving the215 binary as the cumulative
control. No full-program PGO, LTO or static branch weights are used.

## Typed multi-service protocols:228

Eleven closure-reference, typeof, iterator-next and disposal operations use one
typed graph in both modes. LLVM regions are split only at existing fixed C
semantic calls. Bounded scratch cells persist values/resources across those
boundaries; only the thin bridges touch the native scratch-frame SP. The graph
checks definite initialization, C signatures, owning temporary transfers, equal
owner sets at joins and guarded disposal of null/exception results. Normal
calls remain absent from generated handler objects. No opcode C dispatcher is
introduced. Native audit checks exact scratch-frame entry/exit and protected
register access. Profiled ELF compilation also passes.

106 compiler/native checks and both modes'14292 raw/16399 differential/210 call
checks pass, plus upstream language (including resource disposal), closure and
constructor suites. Count228 is a correctness checkpoint; frozen215 remains
the cumulative performance control while the next batch is prepared.

## Final source batch:250/250

The remaining22 primary handlers now have shared typed descriptions, including
reference get/set, methods, dynamic with-environment lookup, iterator close and
call, catch cleanup, array construction, apply/eval, constructor entry and local
arithmetic. The registry has250 generated handlers and zero remaining primary
opcode bodies. Obsolete property/dense/typed-array and iterator-call assembly
bodies are removed. Both storage modes use the same descriptions.

Local arithmetic retains no-call integer and float fast paths and the existing
in-place string concatenation service. Coercion scratch cells have explicit
layout, ownership transfer and C-written output declarations. Consuming calls
invalidate their input cells; undeclared output reads are rejected. Numeric
replacement requires the true guard edge itself to dominate the store. The
constructor frame template preserves native JS entry/return, receiver ownership
and the existing fixed C bridge;2855 base constructions still have zero C base
constructor fallbacks. There is no new per-bytecode C dispatcher.

The250 count describes opcode handlers, not elimination of every assembly
instruction: dispatch, native/JS call frames, exception and C bridge machinery
remain. At the initial250 checkpoint, arithmetic C bridges still contained the legacy
reference-equality shortcut and boolean finalizer-preservation convention; the
subsequent reference-cleanup batch below migrates both to IR. Complex language
algorithms continue in their existing fixed C services. No C runtime/ABI source
was changed. The additional current-function offset is checked against the real
C struct with a compiler static assertion, without changing the generated header.

110 compiler/native tests pass, including instrumented ELF generation. Both
native modes pass14292 raw checks,16399 differential cases (checksum3225258874),
210 call checks,1738 TOS cases,56 binding cases,40 numeric and64 new protocol
cases. Additional ownership244 and interrupt/reentry34 checks pass per mode.
Language, closure, loop, builtin (with --std), BigInt, constructors, truthy,
apply, cached property, indexed, fast-path and comparison suites pass.

The broader interpreter integration suite is **not wholly green**: ordinary mode
has its existing for-await close-order failure; cached mode stops earlier on
object rest destructuring. Both failures were reproduced using the frozen215
binary, with identical diagnostics, and are recorded separately. This batch does
not establish full Test262 conformance. Native execution is macOS AArch64; ELF
is compile/instrumentation/audit coverage.

The intermediate228 Octane run is preserved in checkpoint228. Its identical
cached215 control varied8527→7573 (11.2%), so it cannot establish a performance
change. The final250 checkpoint will compare serially against the frozen215
control, without concurrent builds/tests. No full-program PGO is run.

## Non-PGO checkpoint results and limits

All21 existing bytecode files were loaded without source compilation, with two
full rounds in forward/reverse variant order, and no concurrent builds/tests.
Both C libraries, bytecode files and215 controls were frozen; manifests and
samples record their SHA256 hashes. HandlerO3/C O2, PGO off, LTO off.

| Mode |215 samples / median |250 samples / median | Measured median ratio |
|---|---|---|---:|
| Ordinary |7747,7110 /7428.5 |7373,7843 /7608 |+2.42% |
| Cached |8203,8188 /8195.5 |7837,7692 /7764.5 |−5.26% |

These are raw checkpoint results, **not an accepted speedup or a new performance
baseline**. The identical ordinary control dropped8.22%, and some candidate
suite values varied far more (RayTrace3317→4611; cached RegExp993→675). The
cached deficit remains a full-run observation; it must not be hidden by selecting
a favorable run or averaging only selected suites. There is insufficient stable
evidence to attribute it to a particular handler or to claim no regression.

Separate three-round, rotating/alternating **single-suite diagnostics** then
examined the largest apparent outliers, preserving every sample:

| Diagnostic | Control |250 | Change |
|---|---:|---:|---:|
| Ordinary RayTrace,228 control |4543 |4593 |+1.10% |
| Cached RayTrace,228 control |4987 |5081 |+1.88% |
| Cached RegExp,215 control |1119 |1113 |−0.54% |
| Cached Splay throughput,215 control |10325 |10235 |−0.87% |
| Cached Splay latency score,215 control |27583 |27563 |−0.07% |

The247 intermediate was included in the RayTrace diagnostic: medians4616
ordinary/4962 cached. None reproduced the large full-run outliers. These
measurements narrow the evidence; they do not replace the full-suite result or
establish an overall score. The source migration is committed and correctness
checked;215 remains the accepted cumulative performance control pending a stable
full-suite checkpoint. No cause is assigned to the user's apps or scheduling
without evidence, and no user process was stopped or changed.

Source/object coverage audit confirms250 distinct native opcode addresses in
both modes, with zero generic bytecode fallback relocations and zero normal
calls/returns inside generated handler objects. `make test-asm` includes the new
protocol smoke. It still reaches the separately recorded pre-existing broader
interpreter-suite failures; no claim of a wholly passing integration target is
made.

## Four-round full-suite retest (16:33–16:48)

A later independent full-suite batch ran four rotating rounds /16 serial runs,
with the same frozen215/250 binaries and identical C libraries. No PGO or LTO,
no concurrent compilation/tests. All16 runs were valid. Ordinary total medians
were7958→7939.5 (−0.23%); cached8504.5→8466 (−0.45%). The earlier cached−5.26%
result was not reproduced at that magnitude, but the small overall changes do
not establish a speedup or absence of component regressions.

Ordinary PdfJS remains−3.57% (cached+4.62%); cached Mandreel is−2.76% and its
latency score−4.52%. Cached SplayLatency is−16.38%, with substantial variability
(CV11.53% control/4.02% candidate); cached Splay throughput is−0.53%. These
observations remain open performance findings, without an assigned root cause.
See the [complete retest report](benchmarks/performance-retest-20261111-163301/README.md)
for every component and every untrimmed sample. Earlier samples remain intact.

## SplayLatency diagnosis

A follow-up [diagnosis](benchmarks/splay-latency-diagnosis-20261111/README.md)
found strong sensitivity to the heap/automatic-GC state inherited from preceding
suites, amplified because the Splay RMS includes setup and warmup. Six unprobed
standalone pairs show−0.21% latency score. A new full-suite clock recording using
the original C libraries reproduced−14.00% despite essentially equal Splay
throughput and measurement-phase interval RMS (0.792/0.790 ms). Its longest setup
intervals were24.087/34.217 ms with almost identical thread CPU times.

In a separate diagnostic-only control, collecting preceding garbage and setting
the same initial64 MiB threshold before Splay's clock reduced the full-suite
score gap to+0.43%. This made the215 score worse; it is a causal control, **not a
performance fix or an official score**. GC probes confirm the long setup events
and demonstrate matched allocation trigger points under control. Product GC
rules, runtime/generator sources and frozen production binaries remain unchanged.
The earlier−16.38% observation is preserved; its original processes lacked GC
records, so their exact pauses cannot be retrospectively reconstructed. No
specific handler or preceding suite is assigned as the sole cause.

## Final equality semantic cleanup

The [reference-equality cleanup](REFERENCE_EQUAL_IR.md) removes both
REFERENCE_EQUAL and ARITH_BOOL_FINISH from production assembly. Their identity,
nullish/HTMLDDA, boolean and ordered-release behavior is shared typed IR, with
scratch allocation confined to actual C destructor calls. Numeric entry paths
remain unchanged; opcode coverage remains250/250.115 compiler checks and both
native modes' smoke pass, including265 ownership/finalizer checks. Required
dispatch, native/JS frames and fixed C ABI bridges remain. No GC policy changes.

The equality batch's serial two-round non-PGO comparison to the pre-cleanup250
control measured cached+0.03%, ordinary−2.12%. Ordinary control variation4.72%
prevents a settled performance conclusion; source/ownership migration is complete,
but ordinary no-regression acceptance remains open. See the [untrimmed batch
report](benchmarks/reference-equality-ir-20261111/README.md). Splay GC latency
remains recorded and is not independently blocking at the user's direction.
