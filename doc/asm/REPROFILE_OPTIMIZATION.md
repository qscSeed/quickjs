# Reprofiled ARM64 optimization — 2026-11-08

Production changes are committed as:

- `a888e8e`: adopt the validated direct conditional handlers.
- `ac6974e`: native reference equality, cold-only boolean-result preservation,
  initialized binding reads, and object-this fast paths.

The bytecode format, private register ABI, default C backend, and opt-in stack
cache setting are unchanged. No IC implementation is used.

## New baseline and samples

First adopt direct branches, validate them, and freeze a release archive.
This branch-only checkpoint is the control for further optimization, not the
older pre-branch interpreter. Fresh C and ASM profiles repeat Richards or
Typescript separately, starting after warmup, for 12 seconds at 1 ms intervals.
They are intentionally terminated and excluded from performance timing.

The branch-only profile shows Richards' `js_eq_slow` at 6.2% of self samples,
binding metadata at 3.2%, and strict-this metadata at 0.7%. It has 10,220
main-thread samples; its C control has 10,203. These are sample shares, not
fractions of the throughput gap. Property access and function entry remain
hot. The latter executes inside `JS_CallInternal` in ASM, while the original
C function also contains the entire C interpreter, so their self percentages
cannot be directly subtracted.

## Changes selected from the profile

### Reference comparisons and boolean lifetimes

Object/object pointer equality, object/null/undefined loose equality and
null/undefined strict equality now follow the original C fast cases. Annex B
HTMLDDA behavior is preserved, with the private bitfield byte checked at
startup independently of NDEBUG. Numeric paths are unchanged; strings,
coercion, BigInt and unsupported combinations retain existing helpers.

`ARITH_BOOL_FINISH` previously saved the boolean on the native stack before
every release. It now keeps the result in x11 and preserves x10/x11 only
when a reference actually reaches zero and C destruction is necessary.
The same mechanism preserves a range cursor/count when needed. This is not
a stack-top cache or a C ABI change.

### Initialized bindings and object receivers

`get_var` and `get_var_undef` directly read the existing reference cell when
initialized. Metadata is queried only on the uninitialized branch, retaining
lexical errors, dynamic global resolution and missing-name behavior.
The earlier closure optimization covered `get_var_ref*`; these are additional
binding paths.

An object receiver is returned unchanged by both strict and non-strict `this`
conversion. Checking that tag first avoids strict-mode metadata queries in the
common case. Non-object receivers still follow strict-mode, null/undefined
global substitution and primitive boxing paths.

## Independent fixed-work measurements

All use the existing serialized Octane functions. Runtime reads no JS source.
Three-round staged comparisons observed +4.0% Richards / +0.6% Typescript for
comparison/boolean changes, then +1.2% / approximately unchanged for the binding
and receiver changes. Small staged differences should not be added together.

The final confirmation rotates pristine C, frozen branch-only ASM and final
ASM for five fresh processes each. Richards: 30 warmup + 1,000 measured calls;
Typescript: 1 warmup + 2 measured calls. Loading, warmup and destruction are
outside the timer. All queue/count and compiler checksum checks pass. Stack
cache, tracing, sanitizers and LTO are disabled; runtimes/loaders use `-O2` and
an 8 MiB JS stack. This is fixed-work throughput, not official Octane scoring.

| Workload | Pristine C | Branch-only ASM | Final ASM | Final / branch throughput | Final / C throughput |
| --- | ---: | ---: | ---: | ---: | ---: |
| Richards, time per call | 1.655 ms | 1.838 ms | 1.743 ms | +5.5% | -5.0% |
| Typescript, time per call | 795.443 ms | 840.194 ms | 831.511 ms | +1.0% | -4.3% |

CVs C/branch/final are Richards 1.38%/0.22%/0.55%, Typescript
0.65%/0.22%/1.00%. The Typescript gain is small relative to observed variation;
the Richards gain is clearer. These measurements do not imply the residual
gap has been fully attributed or eliminated.

## Sample again after optimization

Fresh profiles use the final release binaries, with no counters or timing
results taken from sampled processes. Main-thread totals C/ASM are Richards
10258/10,200 and Typescript 10119/9,640 (see raw summary for exact C totals).

| Helper self-share in ASM | Richards branch-only | Richards final | Typescript branch-only | Typescript final |
| --- | ---: | ---: | ---: | ---: |
| js_eq_slow | 6.19% | 0 sampled | 0.69% | 0.04% |
| js_asm_binding_info | 3.15% | 0 sampled | below 1% | 0 sampled |
| js_asm_control_strict_this | 0.66% | 0 sampled | below 1% | 0 sampled |

Zero samples do not prove zero calls or deletion of those functions; fallback
services remain. The changes have moved common work into ordinary handlers.
The remaining hot regions include native property reads and JS function/frame
setup. They are next profiling candidates, not an exact decomposition of the
remaining 5% / 4% fixed-work gap.

## Validation

Normal, cache-enabled and ASan+UBSan builds pass the directed suites; normal
and sanitizer upstream suites pass all ten tests. New checks include:

- 3,153 equality checks, including a fixed pristine-C signature across
  primitive/reference combinations, coercion callbacks and proxies.
- 45 global binding / receiver checks, covering missing names, getter
  redefinition, TDZ, strict primitives and non-strict boxing.
- 223 ownership checks. New finalizers legally clobber x10/x11, exercising
  boolean preservation through real destruction of one or both operands.
  HTMLDDA equality is tested through a native fixture.
- Existing 57 property, 1,738 numerical/transition, 161 raw bytecode and
  34 interrupt/reentry checks pass.

Mach-O entry/dispatch auditing and AArch64 Linux cross-assembly pass. Assembly
memory accesses are not instrumented by sanitizers; leak detection is disabled.
The existing `for await` close-order integration failure remains identical to
the original C baseline; the first 14 integration groups pass.

## Reproduction and artifact identity

`tools/bench-octane-focus.py` runs rotated serial comparisons, verifies binary
and bytecode hashes, preserves raw values/CVs and rejects source loads or
incorrect backend/file-count markers. It never overwrites an existing phase.

```sh
python3 tools/bench-octane-focus.py ARTIFACT_DIR \
  --variants c asm final --rounds 5 --tag NEW_PHASE \
  --bytecode-dir SHARED_BYTECODE_DIR
```

Here `focus-asm` is deliberately the frozen branch-only control; `focus-final`
is `ac6974e`. Existing standalone pristine C and pre-branch ASM binaries are
also reused for complete-suite comparisons. `--baseline-asm` extends the full
bytecode benchmark tool with a third earlier-ASM control and rotated order;
the two-backend and `--tos` modes remain supported.

Full raw sampling reports, frozen archives/binaries and diagnostics reside in:

- `../quickjs-ic-bench/arm64-reprofile-20261108`
- `../quickjs-ic-bench/arm64-reprofile-post-20261108`
- `../quickjs-ic-bench/arm64-reprofile-octane-20261108`

Compact evidence and the final complete-suite result follow below.

## Complete Octane bytecode confirmation

Three variants run serially in rotated order for three rounds each: pristine
C, frozen pre-branch ASM `f77b498`, and final ASM `ac6974e`. All nine processes
pass all 18 score entries (17 component scores plus total), with exactly
21 bytecode files and zero source-file loads. Intrinsic Octane eval/new
Function behavior is unchanged. All variants use the same bytecode manifest;
no IC, trace, sanitizer, LTO or stack cache is enabled. Source, archive and
binary identities are preserved in the evidence.

The machine stayed on AC power (57% to 66% charge), with no recorded thermal
or performance warnings at either endpoint. There was no concurrent engine
build, profile or other benchmark from this task during these runs.

| Metric | Pristine C median | Earlier ASM median | Final ASM median | Final / earlier ASM | Final / C |
| --- | ---: | ---: | ---: | ---: | ---: |
| Score (version 9) | 7342 | 6788 | 7482 | +10.2% | +1.9% |
| Richards | 2132 | 1650 | 1998 | +21.1% | -6.3% |
| Typescript | 35068 | 28215 | 33283 | +18.0% | -5.1% |

Total-score values are C 7443/7269/7342, earlier ASM 6799/6788/6777,
final ASM 7519/7482/7192. CVs are 1.19%, 0.16% and 2.42%, respectively.
The +10.2% improvement over earlier ASM is consistent across the rounds.
The +1.9% median over C is smaller than final-ASM variation; the last final
process scores below its C control. **This does not establish a stable win
over C.** The remaining Richards/Typescript gaps are still present.

Component changes are not uniform: CodeLoad's median is 1.2% below earlier
ASM. The largest remaining C-relative gaps include DeltaBlue -8.0%, RayTrace
-7.0%, Box2D -6.3% and Richards -6.3%. No claim is made that all opcodes or
workloads now outperform the C VM.

The full-suite improvement relative to the old ASM is Richards +21.1% and
Typescript +18.0%, consistent with the conditional-handler diagnosis and the
additional smaller post-branch gains. Different harnesses and sessions must
not be combined to infer an exact per-change contribution.

Evidence:

- [Full-suite comparison](benchmarks/reprofile/octane/comparison.md),
  [raw runs](benchmarks/reprofile/octane/runs.json),
  [build identities](benchmarks/reprofile/octane/baseline.json).
- [Final fixed-work confirmation](benchmarks/reprofile/final-focus/summary.json),
  [comparison phase](benchmarks/reprofile/compare-phase/summary.json),
  [binding phase](benchmarks/reprofile/meta-phase/summary.json).
- [Branch-only samples](benchmarks/reprofile/pre/flat-summary.json),
  [final samples](benchmarks/reprofile/post/flat-summary.json).
- [Validation](benchmarks/reprofile/validation/checks.json).

The checkout is restored to the ordinary release ASM build; the cache stays
opt-in. Historical cache measurements predate direct ordinary conditional
handlers and should not be treated as an estimate of cache benefit now.

## Follow-up: controlled gap verification

[Gap verification](GAP_VALIDATION.md) adds 12-round property/state counterfactuals,
a code-layout control, tiny JS/native call probes and actual call-shape counts.
The call-path probes show a 1.90–2.13 ns relative JS-call excess; transferring
that cost to real workloads remains a conditional model. The six-field state
saving does not survive the layout control as a reliable effect, so the earlier
sample budget must not be treated as recoverable attribution.
