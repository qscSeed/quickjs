# Numeric, constructor and indexed execution paths, 2026-11-09

The active target is stricter than the earlier total-score target: every one of
Octane's 17 components, including both latency components, must outperform both
pristine non-IC C and pre-internal-call ASM. This work has not yet established
that result. A three-round complete-suite screen has finished for the numeric/constructor/
indexed checkpoint; a further truthy follow-up is under validation. Isolated
suites and fixed-work probes are diagnostics only.

Changes are confined to interpreter execution paths and bridge services. The
C interpreter, bytecode format, public header, benchmark inputs, GC policy,
heap thresholds, warmup and 8 MiB benchmark stack limit are unchanged. Timings
use serialized bytecode and leave intrinsic eval/new Function intact.

## Numeric paths

Division now handles integer fractional results, floating/mixed numeric values,
signed zero and int32 overflow without the coercion helper. Negation handles
float, int, boolean and null values. Both normal and cached entries preserve
operand state on coercion/BigInt misses. Internal tests compare tags and
payloads against the existing C arithmetic services, including explicit float
representations at integer/zero boundaries. Separate JS tests cover coercion
order, throwing conversions, Symbol and BigInt.

Five rotated isolated-RayTrace rounds compared layout-matched legacy, division,
negation and combined entries. Division alone scored 4556 versus legacy 4491
(+1.45%), and the actual frozen previous release scored 4516. Negation and the
combined candidate did not establish an additional stable gain. These results
do not establish an all-case win or a decomposition of the full-suite gap.

A diagnostic-only counter build measured 100 renders after five warmups plus
module initialization. Division service entries fell from 2,260,230 to 210;
negation entries fell from 508,620 to zero. Diagnostic timings are excluded.
Large reductions in helper counts did not translate into equivalent score
improvements.

## Base constructors

Ordinary base bytecode constructors prepare their receiver with the original
prototype/allocation algorithm, then enter an assembly-owned child frame. A
macro shares frame-entry code with ordinary calls while emitting a separate
constructor entry. new.target is borrowed from the parent operands. The
receiver remains separately owned until the constructor result selects either
that receiver or an explicitly returned object. Derived/native/bound/proxy
constructors retain their existing C entry.

Both original polls remain: one before constructor validation/allocation, one
before entering the function. Interrupt/overflow helpers return to the
constructor finisher before parent operands unwind, so the receiver is released
in the original order. Runtime and dispatch registers stay invariant. Existing
state and fixed child-header sizes remain 176 and 272 bytes.

A one-word branch forces the generic constructor entry in the control, keeping
all instruction and linked symbol positions unchanged and sharing the C core.
Five rotated isolated-RayTrace rounds scored enabled 4168 versus disabled 4139
(+0.70%), previous release 4160, pristine C 4245 and earlier ASM 3949. There is
substantial time drift in this cohort; it does not establish a reliable gain.
The original diagnostic found approximately 66,594 bytecode constructor calls
and 77,231 native calls per render. Remaining native apply calls are a distinct
path; their count is not a measured slowdown fraction.

Constructor checks cover receiver/result ownership, missing/excess and mapped
arguments, captures/eval, new.target, cross-realm restoration, derived super,
prototype getter reentry/throw, native/bound/proxy fallback and stack overflow.
Directed interrupt checks abort at either poll, including after receiver
allocation and after a user prototype getter. The call suite reports zero
ordinary-bytecode and eligible base-constructor C-helper fallbacks.

## Indexed and length reads

Non-dense integer indexed reads recognize numeric typed arrays and load their
storage directly using the same class/count/pointer guards as
JS_GetPropertyValue. The existing dense-array success path keeps its executed
instruction sequence. A shared cold numeric-load block returns through private
success/miss continuations. Signed widths, uint32-to-double promotion and
float32-to-double conversion match C. BigInt/Float16, out-of-range, noninteger,
proxy and other generic cases retain the property service. Cached reads keep
their result in registers; receiver/key ownership follows the original opcode.

Primitive flat/rope string length reads use their immutable headers; arbitrary
properties and boxed strings retain ordinary lookup. Runtime/static layout
checks cover class IDs and string headers. These additions still need
performance attribution separately from the combined candidate.

Raw tests exercise all three indexed opcodes in normal/cached entry modes,
compare exact numeric tags and values against C, and cover view offsets,
noninteger/string keys, out-of-range indices and detached buffers. The JS suite
also covers conversion order/throw, fresh receiver destruction, indexed update,
proxy fallback, BigInt/Float16 fallback, boxed/wide/rope strings and receiver
identity through inherited getters.

## Validation and pending performance acceptance

The cached and plain ASM modes each pass ten upstream and eight directed JS
suites plus four internal suites: 181 call checks, 8185 raw checks, 223 ownership
checks and 34 interrupt checks. New JS suites pass pristine C: 40 numeric, 40
constructor and 119 indexed checks. Cached C-core ASan+UBSan repeats the 22
suites successfully; assembly memory accesses are uninstrumented and leak
detection is off. Both ELF assembly configurations compile. Native Mach-O
object validation checks 250 distinct handler addresses and no C opcode oracle.
The previously recorded for-await close-order integration failure is outside
these passing suites; make test-asm is not claimed all-green.

Large frozen sources, binaries, raw logs, manifests and experiment scripts are
under the sibling artifact directory
quickjs-ic-bench/arm64-numeric-paths-20261109. The constructors/ subdirectory
holds constructor-only controls; indexed/ holds the combined candidate and
its validation. Full-suite screening uses fresh serial rotated processes and
rejects only explicit wall-clock versus monotonic discontinuities above 100 ms.
Its three rounds are exploratory, not final all-component acceptance.


## Complete-suite screening before truthy changes

Nine fresh serial runs pass all original Octane checks, loading the same 21
serialized inputs and zero source scripts. Three-round total medians are C
7331, earlier ASM 7540 and the numeric/constructor/indexed checkpoint 7936.
These are exploratory: the first C round is substantially slower than its
later rounds. It is retained, and no statistical outlier is discarded.

| Component | vs C score | vs earlier ASM score |
| --- | ---: | ---: |
| Box2D | -0.64% | +0.89% |
| CodeLoad | +0.73% | +1.20% |
| Crypto | +20.80% | +4.50% |
| DeltaBlue | +8.76% | +19.72% |
| EarleyBoyer | +2.45% | +6.89% |
| Gameboy | +7.93% | +9.31% |
| Mandreel | +16.67% | +10.65% |
| MandreelLatency | +10.40% | +2.97% |
| NavierStokes | +35.67% | -2.53% |
| PdfJS | +2.19% | +2.59% |
| RayTrace | -3.32% | +4.61% |
| RegExp | -0.65% | -1.83% |
| Richards | +5.29% | +13.07% |
| Splay | +1.62% | +4.66% |
| SplayLatency | +22.99% | +1.30% |
| Typescript | +0.44% | +5.89% |
| zlib | +23.98% | +11.04% |

Several negative medians remain. This cohort does not establish the target.
Do not report its total-score gain as an all-component result, or transfer its
numbers to the later truthy implementation.

## Truthy follow-up

Diagnostic counts over unchanged original functions locate an additional
borrowed-value helper transition. For 100 RayTrace runs after five warmups,
there are 8,132,985 float and 2,742,285 object truthy calls, including module
initialization. For RegExp's 20 runs/two warmups plus setup, counts are
2,455,020 strings and 786,602 objects. Box2D's 100/five work has 2,789,958
object calls. NavierStokes has only two object calls, so truthy cannot explain
its observed whole-workload gap.

The original assembly service calls JS_ToBool on a borrowed value, duplicating
and releasing reference values before assembly releases its own operand. The
new path computes float/flat-string/rope/object/Symbol/short-BigInt truth
inline, then performs the original owned release. Actual destruction and heap
BigInt fallback keep C services. All four diagnostic workloads now execute zero
truthy C-helper calls and pass their unchanged workload checks. Diagnostic
counter timings are excluded.

A first shared-leaf implementation removed those calls but failed to beat the
previous actual binary in RayTrace, RegExp or Box2D. It is withdrawn. The
selected implementation appends new bodies after the old root exit, retargeting
nine existing conditional instructions. The entire prior 34,504-byte text
prefix changes only at those nine words; all 250 handler positions remain
identical. New text is 36,344 bytes. Cached integer branches and their normal
success sequences are unchanged. The new code has no private BL/RET just to
compute truth.

A five-round matched control retargets the same nine branches to the original
C entries, sharing the C core and all linked symbol positions. The separate
previous binary is the frozen numeric/constructor/indexed checkpoint.

| Fixed-work elapsed change, lower is better | vs matched C-path control | vs actual previous binary | vs pristine C | vs earlier ASM |
| --- | ---: | ---: | ---: | ---: |
| raytrace | -3.12% | -1.99% | +0.80% | -5.09% |
| regexp | -0.18% | -0.24% | -2.09% | -0.14% |
| box2d | -0.45% | -0.88% | -4.71% | -4.99% |
| navier-stokes | +2.22% | +1.98% | -29.62% | +2.49% |

The observed NavierStokes difference persists even though its hot execution
does not use the changed path. This is not causal evidence of a truthy cost.
A follow-up standardizes executable-path lengths and argv[0] for all arms;
it changes no engine stack limit, warmup, heap or workload settings. Its result
must be read separately from this cohort.

Cached release and C-core ASan+UBSan validations now each pass 23 suites,
including 8851 raw checks and 122 directed JS truthy checks. The raw suite uses
an actual allocated rope (ordinary JS concatenation may flatten), checks its
length through all three field opcodes, and covers both branch widths and
predicates, cached/normal entries, lnot, signed zeros, NaN, subnormals, Symbol,
short/heap BigInt and the private HTMLDDA flag. Assembly memory remains
uninstrumented; leak detection is off.

Two still-missing cache transitions merit later investigation: lnot currently
spills before its ordinary entry, and put_array_el materializes its cached
value before entering the normal dense-array store. Their runtime contribution
and any benefit require further controlled measurement, rather than inferring
speedup from the existence of these transitions.


The equal-name NavierStokes follow-up uses ten rotated rounds and the same
fixed 60 invocations/five warmups. Median times are previous 20.076242 ms,
earlier ASM 19.832992 ms, forced C path 20.256033 ms and enabled 19.959525 ms.
Enabled/forced-C changes direction relative to the preceding cohort (-1.46%
instead of +2.22%), despite only two truthy calls in setup. This does not
establish that argv length caused the difference; cohort/time/placement effects
are not isolated. It reinforces that neither whole-workload difference can be
assigned to truthy based on these measurements. Enabled remains 0.64% slower
than earlier ASM in this follow-up; the all-component target is incomplete.

[Archived evidence](benchmarks/numeric-indexed/) contains raw rounds, small
validation logs, source identities and local experiment scripts. Scripts refer
to frozen local artifacts and must not be replayed against arbitrary sources.


The final plain ASM build also passes all 23 suites; both ELF configurations
compile, and the default cached build is restored. Linked positions of all 250
handlers, js_asm_run, JS_CallInternal and js_asm_truthy match the frozen preceding
checkpoint. A final native object audit again validates 250 distinct handlers
and no C opcode oracle. One complete current-candidate bytecode smoke passes
all 17 original components with 21 bytecode files and zero source loads. It is
a correctness check, not a repeated final performance comparison.
