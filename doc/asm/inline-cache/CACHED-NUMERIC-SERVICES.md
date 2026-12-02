# Cached IC performance: numeric C services and sparse-array coverage

Analysis parent: `af66ace`; original pre-IC reference: `68a1166`. This checkpoint
fixes shared C-service frame costs. It does not claim that every cached-mode
regression or missing fast path is resolved.

## What the aggregate hides

A complete three-round, non-PGO/non-LTO cohort compares the frozen original,
the committed parent and a separate spare-capacity transition experiment in
both ABIs. All original 21 workloads/checks/scoring are retained. The accepted
environment has AC power, caffeinate, no sleep/wake, unchanged source/binary
hashes and no overlapping builds/tests/profiles. All samples are kept.

Using only original and parent columns from that cohort:

| Result versus original | Ordinary | Cached |
|---|---:|---:|
| Official total, geometric mean | +2.44% | +0.24% |
| Throughput-only geometric mean | +2.72% | -0.13% |
| Richards | +25.15% | +16.93% |
| DeltaBlue | +28.87% | +18.08% |
| Typescript | -1.88% | -4.75% |
| Splay throughput | -3.47% | -4.92% |
| Crypto | -3.57% | -5.16% |
| CodeLoad | -2.85% | -5.02% |

Cached original scores are 8894/8980/8846; parent 8923/8944/8916. Ordinary
original scores are 8215/8337/8214; parent 8510/8443/8416. Large local gains
are offset by losses elsewhere. This table describes the parent, not the
new C-service fix. The third image's full samples remain archived for cohort
integrity; that separate transition experiment is not merged into this fix.

## Fixed work and ablations

Separate diagnostic drivers load the same 21 files, select a suite, disable
warmup and perform two deterministic body runs per benchmark, preserving all
workload code and checks. macOS `proc_pid_rusage(RUSAGE_INFO_V4)` snapshots
separate process setup from wrapper-to-pre-context-free execution. The latter
includes the selected suite's setup and teardown, so these are not official
timed-region samples or per-handler cycle estimates. Three rotating rounds
retain every sample. C instrumentation and explicit LLVM block counters run
separately from the uninstrumented hardware/score measurements.

Cached Typescript's selected-suite phase adds about 6.6% instructions and 4.5%
cycles versus original in the initial phase cohort. Splay adds about 2.8%
instructions and 3.0% cycles. These are real added execution work; they cannot
all be dismissed as whole-suite latency variation. Crypto has no GC in this
fixed phase; Typescript has six GC calls in both original and parent, and Splay
four in both. Equal GC counts alone do not prove equal GC cost.

The named-read control consumes identical v7 operands and jumps to the existing
original IR lookup. Bypassing named-read ICs increases selected-phase cycles
by 1.17% in Typescript, 5.68% in Gameboy, 16.44% in Richards and 19.44% in
DeltaBlue. Splay changes +0.28%; CodeLoad improves 3.59%. Do not remove a useful
read cache globally on the strength of the aggregate score.

Two further controls separately bypass named-store IC/learning and keyed
IC/learning, restoring the corresponding semantic services. They pass root/
object audits, 27,092 raw-bytecode checks and 421 ownership checks, plus the
original selected workload checks. Keyed bypass reduces Crypto phase
instructions by 4.53% and cycles by 2.71%; Typescript by 1.34% and 1.67%.
Named-store bypass increases Typescript cycles 0.67% and leaves Splay roughly
flat (+0.06%). These controls identify subsystem net costs, not individual
branch latency or universal hit-rate estimates.

## Crypto is not an IC-miss problem

Explicit selected-block LLVM counters pass the existing inherited-root and
native-object audits with zero normal calls. Four 1,000-event calibration cases
prove named/keyed own hits and primitive fallbacks before collecting workload
counts. They use explicit increments, not inferred PGO function/edge counts.

Crypto executes about 4.77 million get_array_el and 1.73 million put_array_el
entries in this workload, yet **zero keyed hash/probe entries**. Its approximately
3.00 million C reads and 1.73 million C writes are all **Array + integer key**.
There are no keyed-record calls for these accesses. A C-service invocation
therefore must not be reported as an IC miss.

An additional pure classification run establishes that all 2,998,004 C reads
are non-fast arrays and hit ordinary own data descriptors. Of 1,727,432 writes,
1,726,904 use non-fast arrays and 1,721,814 update existing writable own data;
5,618 add an absent property. These counts are from a separate diagnostic
process and vary slightly with normal allocation/cache lifetime effects.

The current indexed IR routes array bounds/representation failures directly to
the semantic service; numeric sparse-array descriptors do not reach keyed
normalization/probing. This is an uncovered applicable fast path, not a failure
of a cache that was actually consulted. Typescript has 705,992 corresponding
ordinary own-descriptor C reads in the classification run, plus genuine missing
elements that still require prototype-aware semantics.

## The shared C wrapper adds cost even without learning

Original js_asm_rt_get_key / js_asm_rt_set_key are 5/6-instruction leaf wrappers
ending in tail branches to JS_GetPropertyValue / JS_SetPropertyValue. Adding
conversion, observation and cache learning to those same functions makes the
compiler allocate 64/128-byte frames at entry and save/restore several register
pairs even when the integer-array branch does not execute learning.

The actually executed integer-array paths grow to **22/27 instructions**.
Independent input counts predict 87,231,070 extra wrapper instructions using
the +17/+21 per-call differences. This is about 84% of the 104.4 million extra
Crypto phase instructions in the initial hardware cohort. Counts and hardware
samples come from separate runs, so this is explanatory accounting, not an
exact same-process attribution or a claim about 84% of elapsed time.

## Fix and remaining work

Move conversion/learning/observation into private no_inline C helpers. The public
wrappers publish cur_pc, select the appropriate path and tail-call it. Pass the
already loaded context to either destination so it can be loaded before the
eligibility branch rather than adding a dependent realm lookup after it. The
public C signatures, VM register convention, bytecode schema, generated handler
objects and key/value ownership rules are unchanged. Eligible keys still convert
once; failed conversion releases the setter value and preserves its exception.

Both native modes' compiled wrappers now have no stack operations and no BL.
The learning branch tail-calls its helper, so it adds no wrapper call/return.
C-interpreter text is byte-identical. Native keyed/transition/ownership checks,
four ASan keyed runs (both ABIs, default/zero quarantine), and both complete
pinned test262 runs pass. Each full run keeps the exact upstream failure bytes:
19/52,644 errors, 47 exclusions, 903 skips. No generator change requires another
generator test run; generated native members are retained unchanged.

The final context-sharing fix reduces Crypto selected-phase instructions
**2.83%** and cycles **2.45%** versus the parent. Instruction pairs are
-2.84/-2.84/-2.82%; cycle pairs -2.07/-1.59/-3.68%. Typescript changes
-0.25% instructions / -0.12% cycles. These fixed-work reductions do not
establish a new overall Octane score.

Three serial cached official isolated-score pairs retain the original workloads,
v7 inputs, PGO/LTO off, AC/caffeinate, no sleep/wake and unchanged source hashes.
Crypto parent scores are 3366/3301/3416, fix 3415/3328/3342: geometric-mean change
**+0.02%**, pairs +1.46/+0.82/-2.17%. Typescript parent 35048/35019/35019,
fix 35174/35242/34962: **+0.28%**, pairs +0.36/+0.64/-0.16%. Neither is a
uniform per-round score improvement; do not claim a stable scored Crypto gain
from these samples or equate instructions/cycles with the official score.

Retain this narrow checkpoint for its verified removal of redundant frames,
repeatable fixed-work savings and preserved correctness. It is not completion
of cached performance acceptance. A simpler earlier split is archived
independently: it reduces Crypto
instructions 2.83% but cycles only 0.42%, illustrating why instruction removal
must not be equated with proportional speedup. No new complete Octane score
is claimed for either helper split.

The follow-up [sparse elements stage](SPARSE-ELEMENTS.md) implements the next
substantive fast-path work: ordinary own numeric properties on
non-fast arrays, sharing typed descriptor lookup rather than sending every
access to C or blindly caching every numeric name. Reads must retain the value
before releasing the receiver; writes must check ordinary/writable/non-length
descriptors and publish before releasing the replaced value. Missing elements,
getters, readonly descriptors, negative keys, prototype interceptors and growth
retain correct semantic services. In particular an absent sparse-array element
cannot simply return undefined without the required prototype proof.

An attempted dead-slot-read control using an unaudited add to x20 was rejected
by the existing protected-register audit and is not used in any result. Do not
weaken that audit to obtain a convenient measurement. Original phase-capture
logs' user_ns/system_ns keys contain native raw time values despite their old
labels; analysis uses instructions/cycles, not those misleading time labels.
Subsequent captures call them user_time_raw/system_time_raw. GC nanoseconds
are separately measured with CLOCK_MONOTONIC.

Scripts, complete samples, calibration, classifications, assembly and manifests
are archived in [evidence/cached-numeric-services](evidence/cached-numeric-services/provenance.json).
