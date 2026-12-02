# Exact-kind prototype data completion

Rejected candidate after `ad4e45b`; runtime remains `ad4e45b` and accepted original
remains `68a1166`. Frozen candidate release
images are `.obj-ic-proto-data`; exact-count diagnostic copies live separately
at `.obj-ic-proto-data-counts`. The previous goal turn is concrete progress:
prototype AUTOINIT recovery is committed, verified and measured. This stage
addresses the remaining high-frequency method completion identified by those
counters, without narrowing the original IC goal.

## Change and invariants

For non-length load operations, dispatch exact LOAD_PROTO_FIELD before generic
getter/missing/intrinsic handling. Its cell must be nonnull and valid before
loading the weak holder, current property array, slot index and live value.
Retain the result before the existing result/call continuation. The remaining
supported cases are getter/missing/intrinsic, so the descriptor continuation is
unambiguously a getter after the latter two complete. No function/value is cached
by the IC and no property descriptor is reused across a callback.

Both stack ABIs share this program. Keep the existing class/key/nonzero-layout
proof on its incoming handoff. Leave get_length's intrinsic-oriented program
unchanged; its full emitted instruction sequence and local targets match the
parent. Own-data probes, JS calls/returns and inspected argument/closure loads
also match. No C runtime, bytecode, frame, GPR, helper call or assembly dispatch
change. All three C core objects are byte-identical to the parent.

The generic program remains available for getters, missing properties, intrinsic
TypedArray length and genuine fallbacks. Invalid prototype data still cold-
refreshes, and invalid watched AUTOINIT fallback still uses the preceding fix.
A missing/invalid cell never dereferences a weak holder. Receiver/key variants
retain their original ownership and method-this behavior.

## Emitted work and code-size tradeoff

Full function boundaries include local exit blocks. Cached get_field2 special
completion grows 58 → 69 instructions; get_field is likewise 58 → 69. The
selected valid prototype-method path (object-valued result, reference count
retained, ending at the same shared completion) executes 26 → 19 instructions:
three later kind tests/conditional branches disappear. This is a static path
count, not a wall-time speedup prediction; function size increases 44 bytes in
these examples. No manual padding or function-order changes are used.

The source adds a named prototype_data_value block for an exact diagnostic
counter after validation. That empty source jump is optimized away: complete
__text bytes in both modes are identical before/after adding the label.
Fresh linked integration images are checked after the final source is built.

## Correctness and actual path counts

The weak-holder mutation test now covers all six named/keyed load operations
and every holder path. Removing each exact nonnull or live guard is rejected;
forged cells and the original class/key/layout/owner checks remain in place.
All 198 generator tests pass, including ELF/Mach-O and profile instrumentation.

Both native variants pass the existing 2278 AUTOINIT cases, 2966 keyed cases,
weak/prototype/getter/ownership/initial/transition/shared fixtures and 27092 raw
bytecodes. ASan passes with default and disabled quarantine. Full pinned test262
in ordinary, cached and C modes has exact upstream error bytes: 19/52644,
47 excluded, 903 skipped. No expectations or exclusions change. Standard fresh
profile generate/train/merge/use passes. All 21 regenerated benchmark bytecodes
in both modes are byte-identical to the parent/vector inputs.

The explicit, audited block counters are rebuilt against the candidate. All 16
known-event calibrations and 24 fixed-work suite diagnostics pass. The new
prototype_data_value counter reports completed valid data loads separately from
entry/invalidated records. Typescript completes about 16.939 million method data
loads in this path, with small retained per-process variations. Gameboy's method
continuation has 680463 valid data completions in every sample, preserving
its invalidation/fallback behavior. These diagnostics are not scored timings.

## Benchmark methodology correction

The first scored cohort crosses an observed AC-to-battery transition. Two
unchanged parent components fall about 96/99.6%, while the candidate has large
Richards/SplayLatency lows. macOS power logs independently record repeated
Sleep/DarkWake events in that window. The entire cohort is unsuitable for
acceptance; retain all logs and metadata rather than selecting favorable rows.
It is not evidence of a candidate speedup or a newly introduced slowdown.

A following cohort is superseded by the user's explicit fresh-retest request
after restoring display/wake state. Its data is likewise retained separately.
The final cohort runs from that request with temporary caffeinate -d -i -s:
display-idle, system-idle and system-sleep assertions, released automatically
when the command exits. No permanent power setting is changed. Require AC
before and after every scored process and no system sleep/wake event during
the complete cohort. Record start/end wall timestamps, power, thermal state,
background CPU processes, exact binary hashes and original inputs/checks.

## Performance acceptance

The final retest completed 2026-12-02 09:24:40–09:42:22 +08:00. All 18
scored processes remained on AC; no system Sleep/DarkWake/Wake event occurred.
The temporary caffeinate assertions exited with the run. No builds, tests or
profiles overlapped the scored cohort. Use only this cohort for the decision;
the interrupted and superseded cohorts remain separately archived.

Three-round non-PGO/non-LTO Octane scores, with the original 21 inputs,
checks and scoring. Aggregates below are geometric means of the three scores.

| Variant | Ordinary samples | Ordinary mean | Cached samples | Cached mean |
|---|---|---:|---|---:|
| Original `68a1166` | 8216 / 8317 / 8206 | 8246.18 | 8886 / 8848 / 8996 | 8909.78 |
| Parent `ad4e45b` (retained) | 8379 / 8426 / 8491 | 8431.88 | 8952 / 8888 / 8957 | 8932.28 |
| Candidate (rejected) | 8436 / 8487 / 8463 | 8461.97 | 8923 / 8945 / 8968 | 8945.31 |

Candidate relative to the same-cohort parent:

| Metric | Ordinary | Cached |
|---|---:|---:|
| Official total | +0.357% | +0.146% |
| Throughput, excluding the two latency components | −0.005% | −0.201% |
| Typescript | +0.373% | −0.688% |
| Gameboy | −0.662% | −0.215% |
| CodeLoad | −0.856% | −0.269% |
| RegExp | −0.155% | −0.792% |
| SplayLatency | +7.305% | +5.695% |

Cached RegExp declines in every pair (−1.160/−0.637/−0.578%). Ordinary
Gameboy and CodeLoad also decline in every pair. The small official-total gains
therefore do not establish a useful whole-suite throughput improvement. The
candidate still trails the original in ordinary Gameboy/Typescript/CodeLoad by
2.53/1.83/4.64%, and cached by 4.99/5.87/4.67%.

Focused elapsed-time micros improve: prototype methods ordinary −7.45%, cached
−1.92%. Their matched own-method controls also improve −6.60/−2.07%; those
control kernels have identical instructions. Broad control improvements mean
that the prototype-method timing cannot be attributed wholly to its shorter
selected instruction path. No root-cause claim is made from code position.

Revert the runtime specialization. Retain the stronger weak-holder verifier
mutation tests across all six opcodes and every holder path. All 198 generator
tests pass after reversion; regenerated IR, machine objects and assembly includes
in both ABIs are byte-identical to frozen `ad4e45b` (see
[retained validation](evidence/proto-data/retained-validation.json)). Candidate
correctness, calibrated counters, score samples, power observations and exact
sources remain in [evidence](evidence/proto-data/validation.json). Replay the
archived zero-context patch on `ad4e45b` with
`git apply --unidiff-zero candidate.patch`; both source copies have been checked
byte-for-byte after replay. Text-log trailing whitespace is normalized for git;
raw local run files remain in the object directory.

Keep the accepted original baseline `68a1166` and the full IC objective open.
The next optimization must address remaining original-relative component
losses; this experiment does not advance the production performance baseline.
