# Call-path regression audit, 2026-11-09

The earlier explanation overstated what the call probes established. A tiny,
constant-return callee improved; that did not establish that the complete call
path in Richards or Typescript became cheaper. The same-ABI forced-C control
was faster than the new internal path. This is an implementation regression,
not evidence that deleting C transitions intrinsically slows execution.

## Concrete differences and correction

The internal implementation was not a mechanical deletion of a C call. It
replaced the compiler's entry/exit sequence with handwritten frame preparation,
local cleanup and register restoration. Two redundant operations remained:

1. Return loaded the child state's frame pointer, then its previous frame,
   and later loaded the same parent frame again. It also recovered context
   through the parent's bytecode object although the caller context had
   already been saved. Return now directly reads the child's inline frame,
   reuses that parent-frame pointer and loads the saved caller context.
2. Child entry and exit eagerly wrote PC/SP to the state, even though execution
   already held them in x20/x21. All runtime boundaries that observe PC/SP
   publish them themselves. Normal child entry/exit no longer duplicate those
   stores. Captured-slot closing reads b/sf/context rather than PC/SP; an actual
   destructor still gets PC/SP publication through RELEASE_VALUE.

The C entry/root exit retain their existing state publication. No ownership,
argument-copy, interrupt or exception rule changes. Two NOPs replace the child
state stores, and two unreachable padding NOPs follow the optimized return.
They intentionally preserve every following instruction address so this
counterfactual does not also move the interpreter's handlers.

At the machine-code level the return block shrinks from 16 executed words to
14; the two padding words are after RET. The rest of the text is unchanged,
except for the two state-store-to-NOP substitutions. Production instruction
bytes are checked against the measured candidate.

## Runtime observations and controlled measurements

An eight-second, 1 ms sampling pass for each workload/backend adds phase symbol
aliases without changing any assembly instruction bytes. The local-release
loop and final restore are visible hot phases: their self-sample shares in the
internal backend are Richards 4.25% / 1.45% and Typescript 2.02% / 1.09%.
These shares locate work, not causal slowdown fractions. Different phase
boundaries and incomplete inline/source symbolication prohibit treating
C/ASM self-sample differences as a hardware cost decomposition.

A layout-matched five-round experiment measures the two changes independently
and together. The combined median saving is 24.052 us for Richards and
7.238 ms for Typescript, but its exploratory intervals include zero. Those
five rounds alone are insufficient to establish reliable gains or a fraction
of the whole gap. The changes are also nonadditive.

A separate **12-round confirmation** compares the frozen original and combined
candidate in serial rotated fresh processes, using exactly the same serialized
bytecode. Richards runs 1,000 invocations after 30 warmups; Typescript runs two
after one warmup. Timing uses CLOCK_MONOTONIC. No IC, stack cache, tracing,
sanitizers or compilation of source scripts is included in accepted timings.

| Fixed-work median per original invocation | Original internal path | Corrected path | Saving |
| --- | ---: | ---: | ---: |
| Richards | 1.792579 ms | 1.7615525 ms | 31.0265 us, **1.73%** |
| Typescript | 856.347500 ms | 850.749750 ms | 5.597750 ms, **0.65%** |

Both workloads improve in 11 of 12 paired rounds. Exploratory 95% intervals
from 10,000 joint whole-round bootstrap resamples are 15.2935–62.8115 us and
0.472–8.11175 ms. These are local-session estimates, not universal instruction
costs. The earlier seven-round restore-only comparison is archived as an
exploratory phase, not added to the confirmation effect.

This establishes that unnecessary state management accounted for **part** of
the regression. It does not establish its full source. The five-round cohort's
corrected path still exceeds its same-ABI C-entry control by 2.20% / 1.16%.
Do not subtract the 12-round saving from an older cohort's C/ASM percentage,
or call these measurements a comparison with pristine C. The remaining
entry/setup/cleanup cost has not been causally partitioned.

## Correctness and evidence

A diagnostic writes invalid pointers 1 and 3 into a child's PC/SP instead of
initializing them, and omits exit publication. It passes the upstream/directed
suites, raw/ownership/interrupt/call checks and one fixed-work invocation of
each original bytecode workload after warmup. This specifically tests that
those slots are not observed before the required runtime publication.

The production candidate passes the release and ASan+UBSan C-core tests,
including 57 call, 161 raw, 223 ownership and 34 interrupt checks. Ordinary
bytecode C-helper fallbacks remain zero. Handwritten assembly memory accesses
are not sanitizer-instrumented, and leak detection is off. Optional TOS call
checks pass; ELF assembly compiles and the 250-handler object check passes.
The known baseline for-await integration failure remains separately recorded.
One complete 21-file bytecode Octane run is a correctness smoke, not a repeated
aggregate performance comparison; intrinsic workload eval/new Function is
unchanged.

[Archived evidence](benchmarks/call-path-audit/) includes phase summaries,
controls, poison results, raw timing rounds, code identities and final checks.
Large samples/binaries stay in sibling artifact directory
`quickjs-ic-bench/arm64-call-path-audit-20261108/`. Experimental control scripts
start from the `87bf13c` source/build; they must not be run assuming an arbitrary
newer working tree. The primary change is in `quickjs-asm-calls.S.inc`; bytecode
format and the default C backend are unchanged.

## Direct comparison with pre-internal-call ASM and pristine C

A subsequent five-round serial rotated cohort compares corrected `32fefb6`
with the frozen ASM from before internal JS calls and pristine non-IC C, using
identical bytecode and the same fixed-work harness. These are direct
same-cohort measurements, not subtraction of earlier percentage changes.

| Median elapsed time | Pristine C | Earlier ASM, C-managed JS calls | Corrected internal-call ASM |
| --- | ---: | ---: | ---: |
| Richards | 1.672338 ms | 1.786444 ms | 1.843776 ms |
| Typescript | 801.626500 ms | 857.155500 ms | 873.714500 ms |

Current versus earlier ASM is +3.21% Richards and +1.93% Typescript elapsed
time; versus pristine C it is +10.25% and +8.99%. Richards is slower than
earlier ASM in all five paired rounds; Typescript in three. The exploratory
paired-bootstrap time-excess intervals versus earlier ASM are 25.980–78.670 us
and -19.201–65.313 ms. Thus the Typescript comparison is noisy and does not
establish a stable regression, but neither workload demonstrates a gain over
the earlier ASM. Both C-relative excess intervals remain positive.

The earlier 12-round improvement is relative to `87bf13c`, an intermediate
internal-call implementation. It must not be presented as a gain over the
pre-internal-call ASM or pristine C. [Raw comparison](benchmarks/call-path-audit/current-vs-original/)
records identities, commands and all accepted runs. These two workloads do
not establish an aggregate Octane score result.
