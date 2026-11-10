# Indexed-read IR migration

Date: 2026-11-10. Baseline: `087cd5f`, with 94 generated descriptions, fused
plain stack commits and default LLVM tail duplication. No PGO or LTO is used.

## Scope

`get_array_el` and `get_array_el2` now share one typed operation description
for ordinary and cached entries. The latter preserves the receiver and
replaces the key; the former consumes both operands. They raise the total to
**96 descriptions / 192 cached-build native functions**, leaving **154 runtime
slots** handwritten (153 valid instructions plus `invalid`). Their generated
entry coverage on the previous measured Octane census is **89.34%**, up from
84.49%. This is bytecode execution coverage, not CPU-time share or speedup.
The census is not remeasured with the new version; see its retained limitations.

The native paths preserve the existing dense-array read and all nine numeric
typed-array classes: Uint8Clamped, Int8/Uint8, Int16/Uint16, Int32/Uint32,
Float32 and Float64. Uint32 values above INT32_MAX become doubles; signed
small integers extend correctly, Float32 widens to double and Float64 preserves
its value bits. Ordinary object/key guards precede native memory access.
Bounds checks reject negative int32 indices and detached views before data
loads. Array-buffer construction and fast-array growth limit lengths to
INT32_MAX in this runtime. Unsupported cases use the unchanged property
service: generic keys, strings/proxies/accessors, sparse/out-of-bounds access,
BigInt arrays and Float16 arrays.

`get_array_el3` remains handwritten, including its additional key-normalization
semantics and the legacy typed-array assembly it still needs. Array writes
remain a later stage. This change does not claim to migrate every indexed
operation. The next remaining frequency priorities are `if_false8` (2.50%),
`put_array_el` (1.69%) and `get_var` (1.04%).

## Shared representation and ownership

The field schema adds typed object-class, count and data/value reads using
existing checked layout constants. Float32 loads have a narrow type and an
explicit extension; a checked double-to-i64 bitcast packs numeric results.
All typed-array classes join a shared numeric result before committing, so
receiver release is not separately described for every element type. Tag-phi
verification accepts only proven non-reference tags for immediate results.

The indexed input contract is explicit: a successful native path consumes a
proven integer key, then either releases or preserves the receiver. A dense
element is retained before the receiver can be destroyed. The backend now
uses declared pop/push counts and input effects for result placement and
cached-owner materialization; it no longer infers those choices from a unary
keep flag. A cached key is consumed, while the receiver below it can remain
owned on the stack.

Only actual zero-count destruction enters the assembly/C finalizer bridge.
Before that bridge, a cached key is materialized and the retained result is
saved across C. Slow property lookup consumes the key using the existing
service, and error exits preserve the original unwind stack shape: either
drop the consumed key or replace it with undefined beside a kept receiver.
Normal dispatch and the VM/JS/C frame ABI remain unchanged. Native audits
report zero ordinary handler calls/returns. LLVM default tail duplication
remains enabled, and no artificial branch weights are added.

## Validation

62 compiler/build checks pass. Added malformed programs cover unchecked keys,
float-width errors and forged reference tags through phi nodes. Mach-O and
ELF instrumentation objects exercise indexed entries in both storage modes;
these are compile/audit checks, not whole-program PGO runs. Complete Mach-O
plain/cached, ELF cached and trace modules pass audits as well.

Plain, cached and ASan+UBSan cached builds pass 16,399 differential cases
(checksum 3225258874), **11,910 raw-bytecode checks**, 210 JS-call checks,
244 ownership checks and 34 interrupt checks. Plain and cached pass ten
upstream suites. The new raw tests also pass against the frozen pre-migration
assembly, confirming that they preserve its observable contracts.

The raw tests cover all three indexed opcodes and both entry modes; numeric
representation, view offsets, detached buffers, BigInt/Float16 fallbacks;
receiver/key preservation and exception cleanup for primitive receivers,
proxies, accessors and throwing coercions. Last-owner array tests inspect the
retained element and materialized key from inside the array finalizer, then
verify exactly-once element destruction and exact stack/PC state.

The complete integration target still stops at the known C-baseline
`for await` close-order issue. No full Test262, ELF runtime or unwinder execution
is claimed. Generated LLVM memory accesses are not sanitizer-instrumented.

[Raw evidence](benchmarks/indexed-ir-20261110/README.md) retains the census,
source/binary provenance, native text hashes, audits and actual test output.

## Non-PGO performance comparison

The frozen 94- and 96-description versions each execute the same 21 offline
bytecode files three times in each storage mode, serially with rotating order.
All twelve runs validate backend and corpus loading. C VM native text matches
before/after in both modes. LLVM default tail duplication stays enabled.
There is no PGO, LTO or artificial handler branch metadata. No compilation or
regression suite runs alongside the benchmark.

| Group | Scores | Median | CV |
| --- | --- | ---: | ---: |
| `before_plain` | 7349, 7488, 7479 | 7479 | 1.05% |
| `after_plain` | 7376, 7455, 7419 | 7419 | 0.53% |
| `before_tos` | 7882, 7919, 7777 | 7882 | 0.94% |
| `after_tos` | 7940, 7819, 7928 | 7928 | 0.84% |

Ratios of total-score medians are plain **-0.80%** and cached
**+0.58%**. Paired changes vary in sign; three rounds do not establish a
stable total-score speedup or regression. Core placement/frequency are not
pinned, and these are local results on the same corpus, not held-out workloads.
Both groups run on AC without reported thermal warnings.

The component results must not be hidden by the small total-score changes:
plain **PdfJS is -3.94%** (before CV 0.87%, after 0.47%) and **NavierStokes
is -1.65%** (before CV 0.41%, after 0.06%). Both decline in all three paired
rounds. These are material local component regressions requiring follow-up;
this stage is not declared performance-neutral.

Cached Mandreel is +4.18% and zlib +3.45%, while cached SplayLatency is -5.76%
with a much noisier baseline (15.50% CV). Every component's raw scores,
medians, ratios and CV remain available in `summary.json`.

Machine inspection confirms that the typed-array class selection changes
from the legacy indirect assembly table to LLVM's conditional tree and a
shared numeric result. Reloading receiver data after reference-element retain
is also visible in generated code. Neither has been isolated as the PdfJS
cause. No blanket disabling of tail duplication or speculative reference-count
assumptions is made to hide these results. Further performance work should
isolate those components and changes before attributing the regressions.

A [targeted diagnosis](INDEXED_REGRESSION_DIAGNOSIS.md) subsequently reproduces
the NavierStokes loss and tests operand pairing, while standalone PdfJS does
not reproduce the original 3.94% magnitude. The original measurements remain
unchanged; no experimental lowering is adopted without full-suite validation.
