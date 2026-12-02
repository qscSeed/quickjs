# Byte-identical final branch compaction

Candidate after `22e0cce` (runtime parent `ad4e45b`). Accepted original remains
`68a1166`. This stage addresses measured cold compilation work after feedback
operands were introduced. This compiler fix is retained; final IC performance acceptance remains open.

## Evidence leading to the change

The earlier final-bytecode writer already removed the separate encode/copy/remap
pass. Do not attribute the remaining CodeLoad deficit to that removed pass.
Fresh unscored compiler-phase copies run the original CodeLoad bodies for 64
fixed iterations each, without warmup, loading the same 21 bytecode files and
retaining their original checks. Every process compiles 38016 functions.

Median diagnostic nanoseconds per completed function, three processes per mode:

| Phase | Original ordinary | Parent ordinary | Original cached | Parent cached |
|---|---:|---:|---:|---:|
| Resolve variables | 1125.4 | 1130.4 | 1125.1 | 1130.3 |
| Resolve labels, inclusive | 1713.6 | 1841.8 | 1735.1 | 1856.2 |
| Instruction emission | 866.0 | 778.4 | 862.9 | 775.3 |
| Final branch shrinking | 95.9 | 319.8 | 95.5 | 318.2 |
| Debug source table | 660.4 | 652.0 | 683.7 | 669.1 |
| Compute stack depth | 410.2 | 399.6 | 404.4 | 399.0 |
| Materialize bytecode function | 83.9 | 84.8 | 83.1 | 83.4 |

These are diagnostic phase clocks, with allocation counters and clock overhead,
not uninstrumented acceptance timing. Inclusive label resolution contains the
emission/shrinking/debug subphases. The fixed work establishes comparable work
counts; it does not establish an additive whole-benchmark speedup.

Final bytecode grows 4022704 to 5236336 bytes in that fixed work. Stack-analysis
requested allocations grow 24136224 to 31418016 bytes, but its measured time
is comparable here. Optional feedback allocation is still lazy. Allocation
figures count requested bytes/calls, not live or resident memory. They do not
prove the cause of all remaining original-relative losses.

## Algorithm and representation

The previous final shrinker shortened branches in emission order. Each shortening
moved the entire following bytecode tail, then traversed every label, subsequent
jump and source entry to subtract the removed bytes. Early width estimates had
been disabled when feedback operands made source distances unreliable, so this
late work grew.

Keep the same emission order and exact width decisions. Record cumulative removed
bytes in compiler-only JumpSlot metadata. Translate a target with a binary search
of earlier jumps when selecting its width. Once all widths are selected, translate
labels and source PCs once, copy retained byte ranges once with two cursors, then
patch branch operands at their final positions. Metadata lookups are logarithmic;
retained byte copying is linear. The code does not repeatedly move the remaining
tail or update all metadata for every removed operand.

JumpSlot grows from 16 to 20 bytes, only during compilation. There is no extra
allocation, persistent feedback/bytecode/frame layout change, VM register change,
new per-bytecode call or handwritten function ordering/padding. The generated
handlers and ordinary-property paths are unchanged. No branch-width heuristic or
serialization version changes. Unused labels at -1, end PCs and non-shrinkable
with-scope branch operands retain the old translation rule.

## Verification

A frozen old-algorithm oracle compares the new algorithm's full output, labels,
source PCs and jump metadata on deterministic mixed streams. It covers exact
8/16-bit boundaries, already-16-bit gotos, forward/backward branches, with-scope
operand positions, opaque feedback operands and unused/end labels. Each of C,
ordinary and cached builds passes 306612 checks. The fixture is wired into
`make test-ic`.

Existing parser/control-flow/debug/serialization/ROM tests pass 53488 checks in
all three modes. Both native builds pass 2278 AUTOINIT checks; C passes 1397.
Both directed compiler fixtures pass ASan with default and disabled quarantine.
All 21 recompiled Octane bytecodes in both native modes are byte-identical to
the frozen parent/vector inputs. Full pinned test262 in all three modes retains
exact upstream error bytes: 19/52644, 47 excluded, 903 skipped. No expectations
or exclusions change. All 198 generator tests and the layout check pass; frozen
native handler/bridge object members are byte-identical to the parent. The
first nested diagnostic driver build had a relative include-path error before
measurement; its corrected run and the failed log are both preserved.

A separate fixed-work parent/candidate diagnostic batch gives:

| Phase, ns/function | Parent ordinary | Candidate ordinary | Parent cached | Candidate cached |
|---|---:|---:|---:|---:|
| Resolve labels, inclusive | 1884.0 | 1797.7 | 1864.4 | 1751.6 |
| Final branch shrinking | 323.5 | 234.6 | 321.2 | 232.9 |

The phase reduces about 27%, while all fixed work counts and bytecodes match.
Requested label-phase allocation bytes rise 14680064 to 15484416 due to the
larger temporary jump records. Do not extrapolate the phase percentage to the
whole benchmark.

## Isolated CodeLoad

Three serial rotating rounds, original suite checks/scoring, non-PGO/non-LTO.
All 18 scored processes stay on AC, no system sleep/wake events occur, and no
build/test/profile work overlaps. Temporary `caffeinate -d -i -s` assertions
end with the command; permanent power settings are unchanged.

| Variant | Ordinary samples | Geometric mean | Cached samples | Geometric mean |
|---|---|---:|---|---:|
| Original | 43655 / 43231 / 43754 | 43546.07 | 43764 / 43479 / 43805 | 43682.43 |
| Parent | 42147 / 41868 / 41485 | 41832.45 | 42047 / 41792 / 42562 | 42132.45 |
| Candidate | 42176 / 42372 / 42392 | 42313.22 | 42310 / 41724 / 42068 | 42033.31 |
| Candidate vs parent | | +1.149% | | −0.235% |
| Candidate vs original | | −2.831% | | −3.775% |

Ordinary pairs are +0.069/+1.204/+2.186%; cached +0.625/−0.163/−1.161%.
A useful cached gain is not established. The remaining original-relative losses
stay open. These isolated scores are separate from full-suite component scores.

## Whole-suite decision

The three-round full cohort completed on AC with no system sleep/wake events.
No builds, tests or profiling overlapped the scored cohort. All inputs/checks,
bytecode/ABI variants, source/binary hashes and process usage remain recorded.

| Variant | Ordinary samples | Geometric mean | Cached samples | Geometric mean |
|---|---|---:|---|---:|
| Original | 8200 / 8374 / 8338 | 8303.66 | 9002 / 9044 / 8971 | 9005.62 |
| Parent | 8406 / 8507 / 8501 | 8471.21 | 8782 / 8610 / 8920 | 8769.75 |
| Candidate | 8489 / 8571 / 8415 | 8491.43 | 8956 / 9002 / 8844 | 8933.75 |

| Metric | Ordinary vs parent | Cached vs parent | Ordinary vs original | Cached vs original |
|---|---:|---:|---:|---:|
| Official total | +0.239% | +1.870% | +2.261% | -0.798% |
| Throughput, excluding latency | +0.323% | +1.220% | +2.714% | -0.671% |
| CodeLoad | +1.183% | +0.697% | -2.829% | -3.805% |
| Gameboy | +0.120% | +14.137% | -1.489% | -4.830% |
| Typescript | -0.248% | -0.355% | -2.458% | -6.839% |
| RegExp | +1.830% | -6.359% | +1.341% | -6.193% |
| SplayLatency | -1.223% | +9.567% | -3.031% | -1.375% |

Do not attribute the full total change to a compiler-only optimization. The
cached parent Gameboy scores are 26603/17728/26603; that second-round low
inflates candidate-relative improvement. Candidate cached RegExp scores are
1721/1715/1391 versus parent 1707/1721/1702. The third candidate low is retained,
not discarded or explained by unrelated diagnostic counts. Its actual scored
cause is unproven. A separate three-round isolated RegExp batch stays on AC
with no sleep/wake events. Ordinary parent scores 1699/1709/1695 versus candidate
1707/1699/1707 (+0.196%). Cached parent scores 1717/1719/1721 versus candidate
1705/1699/1709 (−0.853%, all three pairs lower). It does not reproduce 1391, but
the smaller cached regression remains explicitly open. No GC/layout cause is
asserted from these timings. The candidate remains +1.469/+0.255% versus the
original in that isolated cohort; isolated and combined scores are not pooled.
Stable original-relative Gameboy/Typescript/CodeLoad deficits remain open.

## Compilation scaling

Separate directed work compiles functions with 32/256/2048/8192 conditional
property loads. Preflight executes each function with true and false conditions
and checks the sum. All parent/candidate serialized outputs have identical
length and SHA-256, in every process and both modes. Three rotating rounds use
fixed compile/free iteration counts; preflight, serialization and file output
are outside the measured compile/free loop. This is distinct from Octane.

| Branches | Ordinary parent ms | Ordinary candidate ms | Elapsed change | Cached parent ms | Cached candidate ms | Elapsed change |
|---:|---:|---:|---:|---:|---:|---:|
| 32 | 0.0213 | 0.0206 | -3.45% | 0.0239 | 0.0227 | -4.87% |
| 256 | 0.2258 | 0.1407 | -37.70% | 0.2193 | 0.1396 | -36.33% |
| 2048 | 7.0378 | 1.1447 | -83.74% | 7.1056 | 1.1449 | -83.89% |
| 8192 | 103.0203 | 4.7913 | -95.35% | 102.5958 | 4.7711 | -95.35% |

Retain this compiler change for identical output, lower measured shrinking work
and substantially better scaling; it does not establish the full IC port's
performance acceptance. No hot runtime/handler change is inferred from the
compilation microbenchmark. Accepted original remains 68a1166. Raw cohorts,
exact correctness records, scripts and replay patch are preserved in
[evidence](evidence/branch-compaction/validation.json).

The archived zero-context patch replays on `22e0cce` with
`git apply --unidiff-zero candidate.patch`; all four source files have been
compared byte-for-byte after replay.
