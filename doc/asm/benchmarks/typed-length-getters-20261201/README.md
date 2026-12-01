# TypedArray length and descriptor-selected getter calls

Follow-up: [ordinary-property classification diagnosis and fix](../getter-data-path-20261201/README.md) identifies the added hot-path work and records recovery with commit `3a5037e`. The results below remain the original pre-fix cohort.

Two separate implementation commits retain a performance baseline:

- `66b5564`: validate the actual length descriptor and read intrinsic TypedArray length in IR.
- `4fee98f`: pass an already-selected getter directly to the native invocation path.

The frozen prior implementation is faa2a2e, the same `.obj-builtin-v2` binaries used in the preceding builtin semantic suite. This is not the original C-builtin baseline. All modes use C O2 / generated handlers O3, with PGO and LTO disabled.

## Gameboy, three serial rounds

Every fresh process loads the original 21 serialized bytecode files and executes only the original Gameboy suite through the existing suite filter. Warmup, adaptive work counts, correctness checks and score formula are unchanged. Three variants per ABI run in rotating order for three rounds (18 processes). All runs passed; all samples are retained. No build or profiler overlaps these measurements. Scores below are geometric means; higher is better.

| ABI | Before | Length only | Both changes | Length / before | Both / before | Getter increment over length |
|---|---:|---:|---:|---:|---:|---:|
| plain | 22292.0 | 24103.5 | 24310.9 | +8.13% | +9.06% | +0.86% |
| tos | 25798.2 | 27831.6 | 27111.0 | +7.88% | +5.09% | -2.59% |

| ABI | Before scores | Length scores | Both scores |
|---|---|---|---|
| plain | 22278 / 22299 / 22299 | 24229 / 24008 / 24074 | 24296 / 24251 / 24386 |
| tos | 25874 / 25824 / 25697 | 27832 / 27885 / 27778 | 27358 / 27178 / 26800 |

Length-only improves both ABIs by approximately 8% in every pair. Adding getter invocation improves ordinary Gameboy by another 0.86%, but reduces cached Gameboy by 2.59% against length-only (all three pairs lower). Both changes together remain +9.06% ordinary / +5.09% cached against before. The cached incremental decline is retained as an unresolved effect; it is not represented as an improvement or automatically attributed to code placement. The recommended Gameboy performance baseline is the length-only commit; the getter commit remains separately reviewable. No padding or code-position workaround is applied.

## Separate fixed-work micro cohort

Six balanced pairs per ABI compare before with both changes, using matching fixed iteration counts and checksums (144 workload samples). These loops include property lookup, operand ownership and surrounding JS execution; they are not pure getter-call costs. Workloads within a process share a runtime. Lower elapsed time is better.

| Workload | Ordinary elapsed change | Cached elapsed change |
|---|---:|---:|
| taLength | -45.10% | -48.67% |
| arrayLength | -0.91% | +0.47% |
| ownGetter | -41.95% | -39.79% |
| protoGetter | -41.86% | -44.78% |
| CGetter | -15.91% | -8.55% |
| dataField | -0.09% | +0.20% |

TypedArray length is approximately 45–49% faster in this loop. JS getter loops are approximately 40–45% faster; the Map native-getter loop is 9–16% faster. Ordinary data-field and Array.length controls have exploratory 95% paired log-t intervals crossing zero. Complete values and intervals are in measurements.json. These micro improvements do not establish a whole-suite gain.

## Implementation and limits

The length path uses the existing IR shape/prototype lookup, allowing TypedArray non-index length misses to continue to the prototype. After selecting an accessor, it verifies receiver class, getter class, C prototype and exact intrinsic C-code identity through a private read-only constant. It then reads the same count field as the C intrinsic, with no allocation or callback. Own data/accessor shadowing and prototype rewrites are observed by the lookup itself; no prototype cache or invalidation protocol is introduced. Detached and resized views follow the existing count semantics.

The generic path covers named field handlers (`get_field`, `get_field2`, `get_length`) and their supported extended primitive/Array lookups. The IR retains the actual getter before invocation so descriptor deletion during execution or polling cannot free it. Ordinary JS getters use shared native frame construction/return and preserve the original receiver. Native C functions use the existing C function ABI without repeating property lookup; other callable classes and suspended functions use the generic call fallback. Dynamic indexed keys, proxies and unsupported exotic lookup cases retain their existing semantic fallback.

Getter frames share the call/constructor frame algorithms. Their cold poll and stack-overflow exits return to getter cleanup before raising, releasing the retained callee exactly once. The 64-byte saved poll arguments are included in the state-base policy. No per-bytecode ordinary call is introduced; final-object audits report zero normal calls for both ABIs (688 ordinary and 948 cached generated functions in the combined version).

A static emitted-code comparison did not reveal new calls or spills in the intrinsic TypedArray-length fast path after adding generic getters. This does not identify the cached Gameboy regression mechanism or rule out placement and other microarchitectural effects. Per user scope, code-position tuning is deferred.

## Validation

All 174 generator/build/frame tests passed, including Mach-O, ELF and profile-instrumented object checks. Both ABIs passed 226 accessor semantic checks, 235 white-box getter frame/owner checks, 61 prototype lookup checks, 469 ordinary JS call checks, 421 ownership checks, 1,156 builtin checks, 1,792 frame-fallback checks and 44 apply checks. The existing bytecode differential remains 16,399 cases with checksum 3225258874. Portable C and CONFIG_CHECK_JSVALUE syntax checks passed.

Directed tests verify own shadowing, arbitrary prototype changes, intrinsic relocation to another prototype, proxies, all TypedArray element classes, detached/resizable views, missing getters, padded arguments, bound/proxy/generator/async getter functions, returned methods, primitive receivers, cross-realm JS/native getters, self-deletion, forced GC, successful and aborting interrupt polls, and native stack overflow. White-box counts confirm that supported getter reads reuse the IR lookup and normal JS getters avoid the C getter helper. Reference counts and current-frame links restore after exceptions and overflow.

The new JS and C fixtures are integrated into `make test-asm`. The Makefile target was dry-run; actual fixture binaries were built and executed using the frozen archive configurations described above. [measurements.json](measurements.json) records all scores, micro samples, input/executable hashes, audits and provenance; [logs](logs) contains raw Gameboy runs and final validation outputs.
