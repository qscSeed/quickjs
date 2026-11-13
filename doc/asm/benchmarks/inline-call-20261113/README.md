# Compact JS call entry inlining (2026-11-13)

Baseline: implementation c692549, frozen `.obj-entry-frame/parent-final`;
experiment parent 936675e; implementation commit 56ba9f6. Same C core objects, handlers O3, C O2, no PGO/LTO
or static branch weights. This experiment changes call0..call3 only. The
ordinary and cached entries compose the same typed native algorithm.

**Default off.** Enable with `make CONFIG_ASM_AARCH64=y ASM_INLINE_CALLS=y`
(or generator `--inline-compact-calls`). This is an experiment, not a new
accepted performance baseline: overall Octane is flat and the cached
multiple-local diagnostic regresses. The option participates in both the
Make configuration stamp and generator artifact fingerprint; trace mode
keeps the shared entry.

`opt-in-identity.json` confirms the final default handler text / bridge source
equal the accepted baseline, and enabled text / bridge source equal the timed
candidate. Rebuilt C core objects also match byte for byte in both modes.

## Implementation

Previously the invocation handler marshalled six arguments, branched to an
assembly bridge, BL-linked a shared entry, and transferred to a separate
initializer. The selected candidate composes the object/class guard, frame
eligibility/poll/limit checks, sizing, borrowed-argument initialization and
callee dispatch in one LLVM function. Bytecode pointer and immutable frame
shape loads remain SSA values across initialization. The implementation
shares `native_entry.enter`, `size_and_allocate` and `initialize`, rather than
copying their algorithms into an opcode template.

Argument copying/padding stays in the shared IR initializer. This matters:
cloning its retain/copy/fill loops into every compact handler regressed the
missing-argument diagnostic. Dynamic-arity calls, methods, constructors, tail
calls, interrupt continuations and C callable fallbacks keep their existing
shared paths. Trace builds keep the existing lowering too.

The selected hot path still contains this local link sequence:

```asm
bl .+8
b qjs_bc_resume_native_invoke_result_callN
mov x0, x30
// inline guards, frame sizing and initialization follow here
```

It does not call an entry helper. The local link supplies a return address
pointing at the result stub and retains the call/return instruction shape.
The child stores that continuation in its existing header. Pure explicit
continuation / BR variants were also measured; the measurements below do
not isolate the processor's return predictor from code-layout and codegen
changes. No claim about an Apple-specific prediction mechanism is implied.

An ordinary GPR captures parent SP before the inline native-SP switch. The
allocation boundary returns an opaque child pointer, so LLVM cannot fold
parent accesses to the new SP or replace the child alias with an entry-SP
value. There is no persistent frame-pointer register or new frame layout.
Object auditing rejects compiler spills/prologues, undeclared SP writes,
parent stores after the switch, malformed local-link targets and unexpected
calls/relocations. Both Mach-O and ELF, with real handler profile
instrumentation, are covered.

The text-size cost is 49,736 -> 51,676 bytes plain (+1,940), and 69,692 ->
73,576 bytes cached (+3,884). C core object hashes match in both modes;
see `machine-evidence.json`.

## Validation and timing

143 compiler/layout/object checks pass. Both modes pass 14,292 raw checks,
210 native-call checks with zero ordinary/base-constructor C fallbacks,
3,808 focused compact-call/frame-shape checks, 16,399 differential
cases (checksum 3225258874), 1,792 fallback checks, 40 constructor checks,
421 ownership checks and 34 interrupt/reentry/stack-limit checks. Evidence
and frozen build hashes are retained beside this file. No compiler or
correctness jobs ran concurrently with timing.

`call-micro.py` and `micro.js` run fixed work in separate processes, serially
alternating variants and rotating cases across rounds. Executable basenames
are padded to the same length. All samples, checksums, process CPU and wall
time are retained, including outliers. Times are milliseconds; lower is
better. These small diagnostics are not an overall interpreter score.

Initial rejected candidates:

- `explicit-continuation`: remove shared BL and use explicit continuation /
  BR returns. call0..call3 do not consistently improve; missing-argument time
  increases 7.71% plain and 3.08% cached in the first 5 x 50M cohort.
- `full-inline`: inline the entire compact entry including argument copying.
  call0..call3 improve roughly 0.4-3.5%, but missing arguments regress
  11.13% plain / 7.30% cached; cached method3 regresses 6.61%.
- `facts` / `linked`: reuse immutable shape snapshots, then restore local
  links / RETs. Neither full-copy version fixes missing-argument regression
  (second 5 x 50M cohort). This is why the selected candidate shares padding.

The `micro/`, `full-inline-micro/` and `linked-micro/` directories preserve
these distinct cohorts; do not compare medians between cohorts as paired
measurements. Rejected patch snapshots are experiments, not adopted changes. The full-inline
generator diff predates tracking its new Python module and is explicitly
labelled partial; its exact generated LLVM IR is archived separately.

Full non-PGO Octane: 12/12 valid runs, three alternating rounds. All 21
bytecode files load in each run; source files loaded = 0. Formal totals retain
both latency scores.

| Mode | Before scores | Inline scores | Median before -> inline | Change |
| --- | --- | --- | --- | ---: |
| Plain | 7905 / 7451 / 7795 | 7790 / 7808 / 7774 | 7795 -> 7790 | -0.06% |
| Cached | 8408 / 8346 / 8323 | 8370 / 8334 / 8455 | 8346 -> 8370 | +0.29% |

This is overall parity, not an established interpreter-wide speedup. Plain
baseline CV is 3.07%, inline 0.22%; cached CV is 0.53% / 0.74%. Plain baseline
SplayLatency falls from 28,498 in round 1 to 12,283 in round 2. All samples
remain included; the latency observation does not replace the official total.
The code is a validated entry-inlining checkpoint, not a promoted overall
performance baseline.

The final valid fixed-work confirmation (`borrowed-long-micro/`) uses five
rounds x 50M iterations. This is a separate cohort from the initial 20M screen
(`micro/`); all values below are within the final cohort.

| Case | Plain before -> inline ms | Time change | Cached before -> inline ms | Time change |
| --- | --- | ---: | --- | ---: |
| loop | 420 -> 419 | -0.24% | 369 -> 371 | +0.54% |
| call0 | 609 -> 617 | +1.31% | 594 -> 584 | -1.68% |
| call1 | 747 -> 750 | +0.40% | 700 -> 667 | -4.71% |
| call2 | 755 -> 755 | 0.00% | 710 -> 678 | -4.51% |
| call3 | 841 -> 840 | -0.12% | 766 -> 731 | -4.57% |
| missing | 797 -> 810 | +1.63% | 856 -> 806 | -5.84% |
| locals8 | 2042 -> 2057 | +0.73% | 1972 -> 2110 | +7.00% |

Cached call1..call3 improve across all five paired rounds. Plain calls are
approximately flat. Missing-argument timings vary substantially; retain their
full distribution rather than interpreting the median as a stable gain.
Cached locals8 is a material regression risk: its first three baseline samples
are 1972/1966/1967 ms versus 2116/2115/2056 inline; the last two pairs are nearly
flat or favor inline. This result does not justify enabling the option by
default. A shared initializer does not by itself guarantee equal performance:
entry register allocation, branches and code placement also change. No PMU
ablation was collected to assign the residual cost to one mechanism.

A subsequent loop-free-only experiment also shared local/capture-slot
initialization. Its timing cohort (`invalid-loop-free-micro/`) was interrupted
by machine sleep: e.g. JS Date.now measured 1,074,687 ms while process CPU was
2,368.7 ms and monotonic elapsed 2,471.4 ms. **The entire cohort is invalid for
performance**, not merely those individual samples. Original logs, IR,
`INVALID.json` and suspend evidence are retained; no result from that cohort
is used to select or score the committed implementation. The extra restriction
is not part of the committed option. Use a fresh awake-machine cohort to
investigate it further.

The final implementation remains the fully evaluated borrowed-argv candidate.
`clock-validation.json` checks timer consistency of the earlier micro cohorts
and separately marks the suspended cohort invalid. No benchmark or correctness
job remains running.

## Reproduction

From the worktree, rebuild the current implementation with:

```sh
python3 doc/asm/benchmarks/entry-frame-20261113/build.py OUTPUT \
  --artifact-root ../quickjs-llvm-handlers --inline-compact-calls
caffeinate -i python3 tools/bench-asm-codegen.py OCTANE_OUTPUT \
  --bytecode-dir ../quickjs-ic-bench/arm64-bytecode-20261108/bytecode \
  --plain before_plain=BEFORE/plain/runner \
  --plain inline_plain=OUTPUT/plain/runner \
  --cached before_tos=BEFORE/tos/runner \
  --cached inline_tos=OUTPUT/tos/runner --rounds 3 --order alternate
```

The final timing artifacts reuse the same frozen C objects, replacing only
generated handlers and root assembly. `freeze.py` records that procedure
and source hashes; its external artifact paths are local historical inputs.
The full build command above rebuilds the C core against current ABI headers.

Keep the machine awake through the cohort; an idle-sleep assertion cannot
prevent every user-initiated sleep. Compare wall-clock and monotonic timings
and invalidate the whole cohort if suspend occurs.
