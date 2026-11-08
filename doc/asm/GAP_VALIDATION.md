# Remaining C/ASM gap: controlled verification, 2026-11-08

The new measurements support a JS call-path excess with the right order of
magnitude to explain much of Richards' remaining gap. They do **not** establish
an exact causal percentage in either real workload. A small property-handler
rewrite recovers a small part of the gap. The earlier sample-based estimate of
state-construction cost is not a demonstrated recoverable contribution.

## Setup and evidence

Engine snapshot: `dabf2fd` (ordinary ASM implementation from `ac6974e`), Apple M5,
Darwin arm64. C uses the pristine upstream archive, commit
`7d1c13c` (full identities in the archived metadata). No IC or TOS cache.
Experimental engine changes were built in the sibling artifact directory
`quickjs-ic-bench/arm64-gap-validation-20261108`; no production engine change is
part of this report.

All timed execution loads serialized `.qbc`, compiled before timing. No timed
source parsing or compilation. Fixed-work Richards runs 1,000 calls after 30
warmups; Typescript runs two calls after one warmup. Each cohort has 12 serial,
rotated rounds in fresh processes. Reported points are differences of medians;
intervals resample complete round blocks jointly, 10,000 repetitions. These
are exploratory intervals from one machine/session, not hardware cost partitions.
No elapsed times are subtracted across different cohorts.

[Raw evidence](benchmarks/gap-validation/) includes commands, binary/bytecode
identities, accepted runs, stdout, validation logs, patches, scripts and hashes.
Large binaries and source trees remain in the sibling artifact directory.
Build scripts contain the original absolute paths. Diagnostic patches use
zero context; apply to the recorded engine snapshot with
`git apply --unidiff-zero`. The first attribution launch failed because a copied
C executable lacked executable mode; it produced no accepted timing data and
was rerun after fixing permissions.

## Real workload counterfactuals

The property variant changes only assembly shape lookup: pair-load flags and
atom, reuse the flags/hash-next load, and shorten property address calculation.
It retains the shifted flags ABI and exactly reuses the baseline C core object.
This tests this particular rewrite, not all possible property optimizations.

The entry variant retains full state initialization but derives hot values from
canonical bytecode/frame/context fields through a private assembly entry.
Lean has identical assembly text to entry, but omits initialization of six
redundant fields (48 bytes out of a 216-byte `JSAsmState`): bytecode pointer,
local/argument/constant-pool pointers, bytecode length and interrupt counter.
Remaining fields, padding and struct size are preserved. Rare paths also derive
these six values from canonical state. Both combines lean and property.

| Median per original workload invocation | Richards | Typescript |
| --- | ---: | ---: |
| C | 1.647249 ms | 796.315250 ms |
| Baseline ASM | 1.745077 ms | 834.519500 ms |
| Remaining time excess | 97.828 us | 38.204250 ms |
| Property rewrite saves | 4.828 us | 2.947750 ms |
| Property saving / remaining excess | 4.94% | 7.72% |
| Entry minus lean saves, initial cohort | 12.814 us | 7.508250 ms |
| Lean net saving versus baseline | -6.642 us | 3.704000 ms |
| Both net saving versus baseline | 17.5295 us | 7.887750 ms |

Property savings have exploratory 95% intervals of 0.168–10.743 us and
1.034–5.223 ms, respectively. The combined savings correspond to 17.92% and
20.65% of this cohort's residual, but the individual changes are not additive.

### Layout control changes the state-initialization conclusion

Entry and lean have byte-identical assembly text (25,696 bytes), but their C
code sizes differ. An additional pair aligns the C method stub and assembly
entry to 4 KiB boundaries, with the first handler aligned to 64 bytes. Linked
addresses of the method stub, entry, property handler and conditional handler
are identical between the pair; see
[matched addresses](benchmarks/gap-validation/aligned-addresses.json).

| Aligned entry minus lean | Point saving | Exploratory 95% interval |
| --- | ---: | ---: |
| Richards | 2.363 us | -4.843 to +10.228 us |
| Typescript | -8.063 ms | -14.238 to +4.772 ms |

Both intervals include zero. The original unaligned saving cannot be assigned
confidently to those six stores. Alignment controls do not remove every possible
compiler/code-layout effect, either. This test does not eliminate all function
boundary or state costs: it removes only six duplicate initializations, keeps
the struct and the rest of the call mechanism, and changes where hot values
are loaded. In particular, the earlier 70%/44% sample-based state budget must
not be described as a measured or recoverable slowdown share.

## Independent call-path probes

First, a public C API loop invokes a tiny JS function (empty return or constant
one), 50 million calls per process. Baseline ASM exceeds C by 1.1115 ns for empty
return and 1.5240 ns for constant one; all 12 rounds are positive. Intervals are
1.066–1.142 ns and 1.476–1.577 ns. This includes entry, dispatch, return and
one/two bytecodes; it does not measure only the C ABI or the JS caller stub.

Second, a serialized JS caller contains 1,000 unrolled `sum += callee()` calls.
The same caller bytecode targets either a JS leaf returning one or a native C
callback returning one. A process invokes the caller 10,000 times (10 million
inner calls), outside warmup; all sums are checked. Method probes instead use
`holder.callee()` or `holder.callee(1)`, retaining the same holder/property lookup
in both target modes. Native callbacks are injected before warmup.

The measured interaction per inner call is:

```
(ASM_JS - ASM_native) - (C_JS - C_native)
```

| Caller shape | C JS / native | ASM JS / native | Interaction | Exploratory 95% interval |
| --- | ---: | ---: | ---: | ---: |
| Plain zero-argument | 8.8664 / 6.7272 ns | 11.31205 / 7.03945 ns | 2.1334 ns | 2.0521–2.1824 ns |
| Method zero-argument | 9.94895 / 8.13815 ns | 12.3314 / 8.5606 ns | 1.9600 ns | 1.8861–2.0116 ns |
| Method one-argument | 10.2970 / 8.5000 ns | 12.61285 / 8.91285 ns | 1.9030 ns | 1.8125–1.9712 ns |

Every interaction is positive in all 12 rounds. This establishes excess in the
relative JS-versus-native call path for these probes. Common caller/property
work is calibrated out under the differential model; this strengthens the case
for investigating calls independently of ordinary property lookup. However,
native and JS paths differ, and backend interactions need not be additive. This
is not a pure measurement of a single instruction sequence, ABI transition, or
state constructor.

## Transfer to actual call populations: conditional model

A separate, untimed instrumented run resets counters after warmup and records
actual bytecode-function entries, argument counts and whether `this` is an
object. Its timings are excluded from all performance results.

| Actual workload count per invocation | Richards | Typescript |
| --- | ---: | ---: |
| All bytecode function entries | 40,487 | 10,775,512 |
| Object receiver, zero arguments | 26,229 | 5,016,451 |
| Object receiver, one argument | 11,906 | 2,568,150 |
| Coverage by these two shapes | 94.19% | 70.39% |
| Model: count0 × 1.960 ns + count1 × 1.903 ns | 74.066 us | 14.719433 ms |
| Model / observed remaining time excess | **75.71%** | **38.53%** |

These last two rows are **conditional predictions, not observed causal shares**.
They require tiny-leaf probe costs to transfer to real functions. The probes
have no locals and matching declared/actual arity; real bodies, constructors,
argument copying, native callbacks and pipeline overlap differ. Object receiver
and argument count alone do not identify every call mechanism. Unmodeled calls
are assigned no cost here, but this is not a proven lower bound: other work can
offset costs. Instrumentation separately found the argument-copy condition on
one Richards entry and 553,879 Typescript entries; that condition does not imply
an allocation on each entry.

The evidence now gives the call-path hypothesis a measured scale and real
workload frequency. Recoverable workload attribution still requires optimizing
that path and observing the original workload improve under controlled layout;
it cannot be inferred merely by multiplying counts or sampling self-time.

## Correctness and remaining scope

Base/property/entry/lean/both pass ten upstream suites plus directed checks
(3,153 comparisons, 45 bindings, 57 properties, 1,738 numeric cases).
Entry/lean/both also pass raw-bytecode (161), ownership (223) and interrupt (34)
checks. The combined variant passes the upstream/directed/raw/ownership tests
with ASan+UBSan C code and omitted fields poisoned to invalid pointers and
`UINT64_MAX`; leak detection is off and assembly memory accesses are not
instrumented. Aligned variants pass language/raw/ownership smoke checks.

These are diagnostic experiments, not a production optimization landing or a
new full Octane suite result. They narrow the next target to JS call entry/return
and its duplicated C/assembly bookkeeping, while leaving the exact internal
split unresolved. They do not show that all remaining property work is optimal
or that all excess comes from C calls.
