# Accepted mainline-port default

Final default: source-span cache, private threaded RegExp dispatch, ordinary
define-field specialization, constant GC-child callback specialization,
primitive TypedArray writes and String/fast-array prototype reads. Numeric IR
already implements native double add/mul, so the redundant extra shortcut
was withdrawn. Captured-variable fusion is migrated and tested but remains
an opt-in experiment after measured case losses. All 250 handlers remain
IR-generated; disabling fusion does not bring back handwritten opcodes.

Both `ASM_INLINE_CALLS` and `ASM_CAPTURED_FUSION` are off by default. Enable the
latter explicitly with:

```sh
make CONFIG_ASM_AARCH64=y CONFIG_ASM_TOS_CACHE=y ASM_CAPTURED_FUSION=y
# Generator equivalent: --tos --fuse-captured-branches
```

The option participates in the Make configuration stamp and generator
fingerprint. Manifest `captured_branch_fusion` reports the effective mode.
Plain/trace builds keep fusion off even when requested. A compiled-artifact
test toggles on/off in one output directory, verifies fingerprint/object
changes, restores the original object and checks both disabled modes. The
experimental Mach-O/ELF profile-instrumented object audits remain exercised.

## Current checks and exact measured-control identity

All 164 compiler/ownership/ABI/layout/object tests pass. The final fresh native
build completes all 66 build/test commands in checks.json. Both modes pass
25,136 raw checks (including protected-page boundaries), 93 captured-branch
interrupt checks, 101 captured JS checks, 40,376 TypedArray oracle checks,
61 prototype checks, 210 native-call checks (zero ordinary/base-constructor
C fallbacks), 16,399 differential cases/checksum 3225258874, 421 ownership
checks, 34 interrupt checks and the existing numeric/indexed/cache/protocol/
frame/language/closure/loop suites.

Both manifests cover 250 runtime handlers, zero remaining handlers, zero
extra runtime calls and zero normal BL calls. Native frame/C boundaries keep
their existing declared calls/returns. The SP-relative root/child frame ABI,
reserved registers, constant-pool register and root CFI are preserved.

`identity.py` compares both rebuilt defaults against the already timed
5e8254f repaired controls: handler/core/root objects **and linked runner**
have equal non-debug section bytes, sizes and addresses, runtime symbols and
runtime relocations. Unchanged support archive objects match byte for byte.
Archive indexes are excluded from the support-object comparison because they
encode member file offsets, including debug-only changes; the independently
equal linked runtime verifies resolution. The rebuilt plain runner is also
directly compared with the primary cohort's actual timed plain runner.
Opt-in handler code independently matches the timed opcode-first experiment.
No default performance claim depends on retiming or inferring equivalence
from source similarity alone.

The retained C source hash equals the stage-1 port hash. The metadata-snapshot
and immediate-list-transfer GC patches are absent. Earlier C-core sanitizer
evidence applies to matching retained components: prototype/TypedArray/GC
oracles and branch polling. Generated assembly accesses are not compiler-
sanitized; leak detection was disabled. Known async-close/cached-destructuring
integration failures remain reproduced baseline failures and are not claimed
fixed. This is not a full Test262 conformance result.

## Accepted non-PGO results

Handlers O3, C O2, no PGO/LTO/static IR branch weights; default GC policy and
official full version-9 Octane scoring, including both latency metrics.

| Cohort | Mode | Pre-port median | Accepted default median | Change |
| --- | --- | ---: | ---: | ---: |
| Primary | Plain | 7990 | 8272 | +3.53% |
| Primary | Cached | 8631 | 8878 | +2.86% |
| Independent cached confirmation | Cached | 8597 | 8830 | +2.71% |

All default/pre-port paired totals are positive: primary plain +0.16% / +4.48%
/ +2.70%, primary cached +2.55% / +2.17% / +4.10%, confirmation cached +3.02%
/ +1.58% / +3.58%. These are measured cohort results, not a guaranteed gain
for every workload. The [primary cohort](../mainline-accept-20261114/README.md)
and [cached confirmation](../mainline-confirm-20261114/README.md) retain every
valid sample, all case scores/CVs, source/binary/bytecode hashes and clock gates.
Their immutable `repaired_tos` control is the final default; their fused
`current_tos` label describes a historical candidate, not the accepted default.
The original C-only interpreter is not a timed comparison in these cohorts.

Fusion is off because the final full confirmation still shows cached zlib
-1.84%, NavierStokes -1.02% and PdfJS -1.26% versus repaired, all three pairs
negative for each case. A +0.37% total median with mixed paired directions
and substantially higher SplayLatency does not establish an incremental gain.
The guard-order repair and rejected fusion results stay archived rather than
being reported as accepted performance.

## Requirement-by-requirement audit

| Requirement | Current evidence / outcome |
| --- | --- |
| Migrate actual mainline changes | `git log 21542da..master` contains implementation commits c03dec8/442c5c5 and three documentation-only commits. Source patches were checked, not just titles. Every mechanism is mapped in the migration inventory. |
| Source cache and RegExp | Current C/include implementations, 3,256,927 line/column oracle checks per mode; 80,452 RegExp executions, 1,258 identical compilations and 208 matching rejections; retained in the exact measured default. |
| Definitions and native IR data paths | Existing define bridge with 228 directed descriptor/ownership/finalizer/OOM checks per enabled/disabled mode; shared prototype and TypedArray graphs with independent C/raw-byte controls; final native checks and full suite above. |
| Arithmetic and captured branch migration | Native double arithmetic reuses existing shared numeric IR; the redundant shortcut was rejected after Crypto regression. Captured composition reuses LTE/branch semantics, is checked in both object formats and has a measured default-off decision. No handler migration remains pending. |
| Continue execution optimization | Property lookup regions and integer fallthrough were repaired with six-round focused controls; captured composition and rejection-guard reordering were implemented and measured, then excluded from the accepted default when complete-suite losses persisted. |
| Preserve ABI, ownership and dispatch cost | Current contract, 164 compiler/object checks, 250 covered handlers, zero extra runtime/normal BL calls, native raw/refcount/interrupt/call checks and exact measured-control runtime identity. No new persistent frame register or per-bytecode C call. |
| Optimize GC execution rather than parameters | Retained constant-callback specialization; current C source matches the port hash; GC control-flow/policy functions match pre-port bodies. Million-node public-GC thread-CPU medians fall 4.17% plain / 7.55% cached in the recorded graph. No threshold, limit or trigger change. |
| Explore deeper GC/algorithm/concurrency opportunities | Two additional implemented private candidates have independent old walker/free controls, graph/list/RC/finalizer traces, C-core sanitizer checks and 1M/2M public-GC measurements; both rejected on weak/mixed gains. Root-layout controls localize scan/promotion cost. Source review identifies shared non-atomic RC/list updates, foreign markers and finalizer ordering as barriers to parallelizing existing callbacks. Threads were an optional technique, not a promised delivered collector. |
| Correctness and non-PGO performance gates | Directed oracles, fresh default tests, matching sanitizer targets, two complete cohorts, focused regression controls, complete hash/clock checks, all valid rows retained. Existing baseline conformance failures remain explicit. |
| Stage changes and leave a reviewable baseline | Separate runtime, shared IR, regression repair, GC experiment, captured composition, guard repair and final default-off commits. Exact patches, source hashes, commands, manifests, raw measurements and this identity/audit are retained. |

The source/evidence mapping is the [migration inventory](../../MAINLINE_OPTIMIZATION_PORT.md).
The [GC execution review](../../GC_EXECUTION_REVIEW.md) records both accepted
and rejected work with its limits. This checkpoint delivers a measured GC
execution improvement and investigated alternatives; it does not claim that
long GC pauses are eliminated or that a parallel collector exists.

Fresh tested binaries are under `.obj-mainline-default-20261114/final/{plain,tos}`.
Scripts use the pinned local support paths shown in their commands; choose
fresh output directories to reproduce without overwriting historical evidence.
Proof.json pins source/binary hashes and configuration; default-off.patch pins
the final option/configuration change before its commit is assigned.
