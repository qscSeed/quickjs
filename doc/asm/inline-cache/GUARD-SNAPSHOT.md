# Forward canonical handler class/kind snapshots

Rejected candidate after `db57c0d`; runtime remains `db57c0d` and accepted
original remains `68a1166`. This experiment
reuses data already loaded by the IC probe. It does not repeat the rejected
prototype-kind CFG split or polymorphic unrolling.

## Reference and change

The pinned local V8 reference uses a decoded scalar handler word in
`AccessorAssembler::HandleLoadICSmiHandlerCase` (`accessor-assembler.cc:654`),
then passes that word and its kind to handler implementations. The QuickJS
representation remains its own private `JSICHandler`: the existing canonical
`fast_guard` is `class_id | kind << 16`, independent of descriptor flags.

A non-own load currently loads this packed guard to test for an ordinary
own-field hit. After that fails, it separately reloads `class_id` before jumping
to the special handler; the continuation then separately reloads `kind`.

Reuse the same loaded word. Its low 16 bits prove the receiver class, and pass
the exact snapshot in existing volatile ABI lane x2. The special continuation
decodes kind from bits 16–23. Keep the original generic special-handler CFG,
validity-before-weak-holder proof, live property reload, retain/release and getter
paths. There is no callback/C boundary between the snapshot and its use.

No new reserved VM register, frame, memory layout, feedback state, serialization
format, bytecode operand, C call or assembly memory access is added. Native
functions already have eight scalar lanes; the declared IC continuation now
consumes (handler pointer, atom, guard word). Stores retain their old descriptor
and transition checks. Both stack ABIs share the same typed program.

## Proof and emitted work

The verifier accepts a packed class comparison only when it truncates this
handler's exact `handler.guard` load to I16 and compares the original receiver
class. Snapshot handoff must use that same handler's I32 guard field; constants,
the atom lane and a different handler are rejected. Unguarded native jumps into
IC entries remain forbidden. Existing layout, key, nonzero identity, vector
bounds, class/kind and owner proofs stay active.

C publication already canonicalizes `fast_guard`, including alias-safe replace,
borrowed primary mirrors and megamorphic moves. The new directed publication
test covers all eight kinds, class IDs 0/object/65535, poisoned packed values,
flags 0xff, alias replace, polymorphic updates/mirror refresh and promotion.
The complete feedback fixture passes 205 checks.

LLVM emits `cmp wClass, wGuard, uxth` instead of another halfword load plus
compare, and `ubfx wKind, wGuard, #16, #8` instead of a byte load in the
continuation. Thus the selected special path removes two redundant metadata
loads, one replaced by a register extraction. The packed load needed by the
ordinary fast check remains. There is no claim that native completion executes
seven fewer instructions as in the earlier, rejected experiment.

Cached get_field shrinks 213 → 208 instructions; each inspected special native
function stays 58 instructions. Checked named-store, compact-call, return,
frame-return and argument/closure-load kernels have identical normalized
instruction sequences and local targets. Own-field selected work is unchanged
apart from guard-register allocation and generated branch addresses; do not
attribute a large own-only microbenchmark change to the removed special loads.
No manual function order, padding or code-address adjustment is used.

## Correctness and counts

All 200 generator tests pass, including forged snapshot and guarded-entry
mutation tests. Both native variants pass the directed IC, keyed, ownership,
getter, weak/prototype, transition, cpool, bytecode and raw-interpreter fixtures.
AUTOINIT passes 2278 checks per native mode, C 1397. The 21 regenerated suite
bytecodes in both modes are byte-identical to the parent/vector inputs.
ASan passes with default and disabled quarantine. Standard fresh PGO
instrument/train/merge/use passes. All three pinned full test262 modes have
exact upstream error bytes: 19/52644, 47 excluded, 903 skipped; no expectations
or exclusions change. Product C core objects are copied from frozen db57c0d.

Separate explicit block-counter copies pass unchanged native ABI/frame/CFI and
object audits, with zero normal calls and no audit exemption. All 16 known-count
calibrations and 24 fixed-work diagnostics pass. Each diagnostic loads all 21
original bytecodes and executes two deterministic body runs per selected suite;
its printed score/elapsed time is not used for acceptance.

Gameboy method counts match all six processes: 5971485 entries, 680474 special
entries, 680463 valid prototype-field completions, eight genuine fallbacks and
three invalidated exits. Typescript completes about 16.939 million prototype
method data loads; retain per-process variations and 76 invalidated exits. The
forwarded kind therefore drives real cached operations, rather than routing
all work through generic lookup.

## Microbenchmarks

Keep the first short-warmup cohort intact. Its first ordinary parent process has
mono 25.709 ns versus later 20.415/20.284 ns, and unrelated call controls also
move. Do not select favorable rows from that batch.

A separate cohort adds a checked, fixed 67108864-iteration arithmetic prelude
before the existing 12 cases, retains the per-case warmup, identical 8-million
operation loops and checksums, and rotates parent/candidate order over three
rounds in both modes. Temporary caffeinate assertions, AC checks and sleep/wake
logs pass; no compilation, test or profile work overlaps its timing.

Elapsed changes versus parent in this warmed cohort:

| Case | Ordinary | Cached |
|---|---:|---:|
| Prototype data | −0.029% | −1.692% |
| Prototype method | −4.438% | −4.381% |
| Own-method control | −0.832% | −0.504% |
| Builtin-method lookup | −5.718% | −1.929% |
| Own mono | −20.575% | −0.120% |
| Own poly | −24.600% | +0.353% |
| Empty-call control | +1.452% | −1.591% |

The own-only ordinary differences are much larger than the selected instruction
change can explain. They are preserved, not attributed to special metadata
forwarding. Prototype-method gains exceed their matched own-method controls;
whole-suite performance still decides whether to retain this candidate.

## Whole-suite acceptance

All 18 scored processes finish on AC with no system sleep/wake event and no
build/test/profile overlap. Original 21 inputs, checks and scoring are unchanged.
Three-round score geometric means:

| Variant | Ordinary samples | Geometric mean | Cached samples | Geometric mean |
|---|---|---:|---|---:|
| Original | 8111 / 8247 / 8282 | 8213.00 | 8988 / 8997 / 8980 | 8988.33 |
| Parent (retained) | 8524 / 8459 / 8436 | 8472.92 | 8938 / 8982 / 8973 | 8964.31 |
| Candidate (rejected) | 8396 / 8456 / 8245 | 8365.19 | 8919 / 8884 / 9026 | 8942.80 |

| Metric | Ordinary vs parent | Cached vs parent | Ordinary vs original | Cached vs original |
|---|---:|---:|---:|---:|
| Official total | -1.271% | -0.240% | +1.853% | -0.507% |
| Throughput, excluding latency | -0.933% | +0.253% | +2.498% | +0.054% |
| Gameboy | +0.040% | +0.022% | -1.711% | -4.928% |
| Typescript | +0.418% | -0.018% | -1.757% | -5.598% |
| CodeLoad | -0.211% | +0.242% | -3.140% | -2.118% |
| RegExp | -0.507% | -0.059% | +15.338% | -0.078% |
| zlib | -3.384% | -0.928% | -3.125% | -2.144% |
| SplayLatency | -7.275% | -6.584% | -4.470% | -6.808% |

Ordinary throughput pairs are -0.617/+0.129/-2.295% (rounded); cached
+0.380/-0.240/+0.621%. Ordinary zlib declines in every pair
(−4.54/−1.39/−4.19%). Keep all samples, including ordinary candidate Crypto's
third-round −23.42% low; do not discard it or assert a GC cause. Local method
micro gains do not establish a useful integrated improvement.

## Fixed-work system counters and scale of the change

Separate uninstrumented fixed-work drivers execute the original Gameboy and
Typescript bodies twice, keep their checks, and load all 21 bytecodes. The OS
reports whole-process retired instructions and cycles (`/usr/bin/time -l`), not
per-handler cycles. Three rotating rounds run after scored timing, without
other benchmarks. These are diagnostic work, not official Octane scores.

| Suite | Ordinary instruction change | Cached instruction change | Ordinary cycle change | Cached cycle change |
|---|---:|---:|---:|---:|
| Gameboy | -0.106% | -0.077% | -0.133% | -0.985% |
| Typescript | -0.398% | -0.122% | -1.391% | -0.440% |

Exact diagnostic block counts put the eligible special rechecks at 3266016 in
Gameboy, and about 17408320 in Typescript. The fixed-work processes retire about
5.8 and 23.8 billion instructions respectively. Removing one selected instruction
per eligible event is about 0.06/0.07% of that work; the byte load is replaced by
one bit-extraction instruction. Compiler allocation and state/traversal variation
can change other instructions, so these ratios are explanatory scale, not an
exact prediction of whole-process speed. This confirms why a focused method
micro can improve while whole-suite impact remains small; it does not explain
all ordinary suite regressions.

Revert the runtime/generator experiment. Retain C canonical-publication checks
(205 per mode) and the correctly typed unguarded-native-entry rejection test.
After reversion all 199 generator tests pass. Regenerated IR, machine objects
and assembly includes in both ABIs are byte-identical to the parent, as recorded
in [retained validation](evidence/guard-snapshot/retained-validation.json).
Candidate sources, both micro cohorts, all 18 scores, exact counters, full
correctness evidence, system-counter samples and replay patch are preserved in
[evidence](evidence/guard-snapshot/validation.json). The zero-context candidate
patch replays on db57c0d using `git apply --unidiff-zero candidate.patch`; all five
candidate source files were compared byte-for-byte after replay. Log trailing
whitespace is normalized; raw local files remain in the object directory.

The accepted original remains 68a1166 and the complete IC objective is active.
The user's requested broader suite review is recorded in [suite review](SUITE-REVIEW.md).
