# Refresh a fallback after prototype delayed initialization

Candidate after `4e989bc`; parent runtime is still `a6d435a`. The accepted
original remains `68a1166` until whole-suite performance acceptance. Frozen
release candidates are `.obj-ic-autoinit`; diagnostic copies are separately
`.obj-ic-autoinit-counts`. Neither may overwrite any earlier frozen stage.

## Problem and final behavior

A cold IC record runs before the property operation. When it finds an inherited
AUTOINIT descriptor, it records FALLBACK. The operation then initializes that
prototype property into ordinary data, while the receiver layout stays the
same. Without a dependency, subsequent matching records remain FALLBACK
indefinitely. The preceding [exact-counter diagnosis](PROBE-COUNTS.md) proves
this for RegExp.prototype.exec, including a real hash-ablated hit after manual
reclassification. This is an optimization/refresh bug, not a wrong JS result.

The classifier now attaches the existing weak validity cell to prototype
AUTOINIT observations. Initialization already invalidates the ancestor shape
before changing its descriptor. The native special continuation recognizes an
invalid watched FALLBACK and invokes the existing cold miss continuation once.
The same layout/key/class guard is updated to the newly applicable handler;
polymorphic capacity is not consumed by merely changing the handler kind.

A live watched fallback continues normal lookup. An unobserved unsupported or
OOM fallback does too. Never load a weak holder on the refresh-only branch.
Only FALLBACK kind can enter it, and the cell is checked nonnull before its
validity word is read. Own AUTOINIT already changes the guarded receiver layout
and gains no redundant ancestor watch. A module initializer may produce VARREF;
its refreshed named-load record stays a genuine fallback without another cell,
reads the live reference value and does not repeatedly cold-record every read.

The normal own/prototype/getter/TypedArray paths, weak-holder proof, class/key/
layout guards, stack owners, PC decoding and C interfaces remain unchanged.
There is no new C helper, call frame, GPR, heap/object/vector layout, bytecode
operand, dispatch step or hot-hit C call. Optional cell allocation uses the
existing nonthrowing runtime allocator and does not replace pending exceptions.

## Correctness and ownership

`tests/test_ic_autoinit.c` passes 2278 checks in each native ABI and 1397 in C:

- Named and keyed reads, receiver-preserving method calls, own initialization,
  one/two ancestor layouts. Actual first records, invalidation, exactly one
  refresh, then 32 consecutive bucket-disabled hits per case.
- Retain-before-release method/result ownership and the original this receiver.
  Prototype destruction invalidates cells, detaches every dependency and frees
  bookkeeping after the cache and fixture owners are released.
- A real module export initializer resolving to VARREF, followed by a real
  exported setter call. Reads observe 73 then 74; named fallback recording
  stabilizes and no value is cached accidentally.
- A pending prototype initializer replaced by a getter before lookup. It
  refreshes to the actual current getter and works with lookup disabled.
- Deliberate optional-observation OOM, exhausting matching cached allocation
  blocks under a zero limit. The original exception pointer is preserved.
  Plain fallback stays safe; the existing keyed C fallback observes again when
  memory is restored, refreshes and stabilizes after two cold records. This
  difference is existing keyed routing, not a new per-hit C helper.

Both ASan modes pass with default and disabled quarantine. Generated handlers
are not ASan-instrumented; real NULL/unobserved and invalidated-cell branches,
bucket ablation and the unchanged machine/CFI audits provide separate coverage.
All 198 generator tests and fresh standard profile generate/train/merge/use
checks pass. Full pinned test262 in all three modes matches the upstream error
bytes: 19/52644 errors, 47 excluded, 903 skipped, with no changed expectations.
Existing reader, keyed, named, initial-ID, weak, shared, getter, ownership and
transition tests pass; native raw-bytecode checks remain 27092 per mode.

All 21 benchmark bytecodes regenerated in both ABIs are byte-identical to the
prefix/vector stage. Full cached get_field/put_field/call2/return/frame-return/
argument/closure-load instruction sequences and local targets match the parent.
Only the relevant special/cold paths change. No manual address tuning.

## Executed-path evidence

Reapply the calibrated selected-block counter script to the candidate. It
passes the same CFI and object audits, all 16 calibrations and all 24 fixed-work
diagnostics. These runs are unscored, not a performance or PGO acceptance test.
For RegExp, every one of the six processes has exactly this get_field2 special
continuation distribution (two deterministic benchmark body runs plus setup):

| Event | Parent | Candidate |
|---|---:|---:|
| Special entries | 254824 | 254824 |
| Original lookup fallback | 254639 | 0 |
| Prototype-data completion | 185 | 254818 |
| Invalidated-record refresh | 0 | 6 |

The six former second accesses now refresh once; the remaining 254633 repeated
fallbacks become actual prototype hits. No whole-suite score is inferred from
that operation-count change. Typescript method original-lookup exits fall from
4508 to zero; prototype completions still vary slightly between processes, so
retain every sample/range. CodeLoad method fallback exits fall 40 → 0. Gameboy
still has eight genuine method fallbacks and its large polymorphic population;
this patch is not claimed to solve those remaining costs.

## Performance acceptance

All 18 original-suite scored runs are valid, with no overlapping tests, builds
or profiling. Release source hashes and binary hashes are unchanged through the
batch. All three raw samples are retained. No thermal warning is reported; per-
process snapshots, elapsed time, hardware/rusage and memory remain in evidence.

| Image | Ordinary samples | Ordinary geometric mean | Cached samples | Cached geometric mean |
|---|---|---:|---|---:|
| Original 68a1166 | 8280, 8302, 8216 | 8265.92 | 8871, 8891, 8975 | 8912.22 |
| Parent 4e989bc (runtime a6d435a) | 8478, 8467, 8376 | 8440.21 | 8918, 8818, 8903 | 8879.56 |
| AUTOINIT refresh candidate | 8133, 8421, 8511 | 8353.43 | 8984, 8927, 8953 | 8954.64 |

| Candidate change | Ordinary vs parent | Cached vs parent | Ordinary vs original | Cached vs original |
|---|---:|---:|---:|---:|
| Official total | -1.03% | +0.85% | +1.06% | +0.48% |
| Throughput excluding latency | -1.22% | +0.41% | +1.63% | +0.06% |
| RegExp | +1.61% | +1.26% | +0.47% | +0.81% |
| Gameboy | -0.67% | +0.40% | -1.79% | -4.33% |
| Typescript | -0.14% | +0.74% | -2.69% | -5.91% |
| CodeLoad | -5.86% | -0.15% | -9.42% | -5.08% |
| Box2D | -10.40% | -0.17% | -1.88% | -0.17% |
| SplayLatency | +0.77% | +8.32% | -5.39% | +8.06% |

RegExp improves in every ordinary and cached paired sample (+1.61/+1.26%
geometric means). The focused delayed-method-read micro improves elapsed time
−5.37/−4.73%. Other controls are mixed: ordinary mono +5.37%, cached mono +2.13%,
ordinary/cached empty calls +1.35/+1.50%, constant +0.06/+0.10%. Keep every control;
identical inspected instruction sequences do not prove all data/frontend costs
are unchanged. Do not attribute every macro score change to the saved lookup.

The first ordinary candidate sample (8133) has Box2D 7982 versus parent 11229
and CodeLoad 35217 versus parent 41549. Later candidate Box2D values are
11218/11240, CodeLoad 41526/41712. This first sample is not removed. It drives
ordinary parent-relative all-sample totals/throughput negative. Do not replace
the total with a chosen subset, declare all regressions noise, or claim this
batch meets the final whole-program acceptance gate.

## Follow-up of the large ordinary sample

After scored work completes, run independent original isolated-suite diagnostics
on the SAME parent/candidate release images, three fresh processes per case.
These isolated samples never replace or get pooled with the full-suite scores.

| Ordinary isolated case | Parent samples | Candidate samples |
|---|---|---|
| Box2D | 6110, 11218, 11131 | 10653, 11196, 11196 |
| CodeLoad | 41489, 42121, 41526 | 42361, 42048, 42265 |

The independent Box2D parent also produces a large low sample. Consequently the
large low result is not unique to the patch. That is not proof that the two low
samples have the same cause. Do not claim the +20.51% isolated geometric ratio
as an optimization: it is dominated by the low parent sample. CodeLoad's isolated
all-sample ratio is +1.23%; it does not reproduce a persistent new 15% slowdown.
The original-relative CodeLoad deficit remains open.

Then run **16 unscored Box2D diagnostics**: four fresh processes × two ABIs ×
parent/candidate, two deterministic body runs plus identical 21-file setup.
The same audited selected-block profiling counts are combined with explicit C
initial-layout and miss counters. A separate engine copy adds integer counters
only; no production source or scored image is changed. All functional checks
succeed. Initial-layout hits are 53480–53487, misses 119–126, evictions 18–35;
loads cold-record 9039–9044, stores 49192–49200 and transition hits 112718–112726.
There is no large miss/identity-churn explosion in these samples. The actual
low scored processes are not instrumented, so this does not retrospectively
explain their low values. Cache/GC/CPU causes are still unproven. No GC threshold
policy is changed and no manual padding/ordering is applied.

## Checkpoint decision

Retain the functional refresh fix: the causal record hole is reproduced, real
recovery/hits are proven, target micro and all six RegExp pairs improve, cached
whole totals improve in all three pairs, and full correctness is unchanged.
Keep `68a1166` as the accepted original; this is an implementation checkpoint,
not final performance acceptance. Material original-relative cached Gameboy,
Typescript and CodeLoad deficits persist, and ordinary low-sample causes remain
open. The overall IC goal remains active.

Next examine the documented ~16.934 million Typescript prototype-method
completions: a handler-kind-directed data path could avoid generic missing/
getter/intrinsic dispatch while preserving class and live-cell guards. Establish
actual emitted work and targeted evidence before another integrated timing batch.
Investigate CodeLoad's cold compile/allocation work separately. Existing fixed
counters provide an oracle; no address tuning or per-bytecode C call is allowed.

All build, correctness/profile, counter, isolated and full-score evidence is
under [evidence/autoinit-refresh](evidence/autoinit-refresh). Saved log/profile
text normalizes trailing whitespace only. The full source hashes and every
recorded counter value remain unchanged.
