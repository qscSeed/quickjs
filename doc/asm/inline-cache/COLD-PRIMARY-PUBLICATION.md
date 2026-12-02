# Prefer newly learned layouts during cold feedback publication

Retained stage after `c5fada5`, compared with frozen `a250c7e` and original
`68a1166`. Runtime publication changes; generated handler objects, bytecodes,
ABI/layout, guards and cache-hit instructions are unchanged.

## Policy and ownership

A monomorphic slot's first layout can be an initialization-only shape. The
old policy keeps it at entry zero after learning other layouts. When learning
a second distinct guard, put the new retained handler at array entry zero and
move the previous owned primary into entry one. On subsequent new guards,
swap the newly appended entry with entry zero. The inline primary remains a
borrowed mirror of array entry zero. All layouts remain available; the limit
is still four. Existing-guard refreshes update their current array positions.
This is recency on *new-layout publication*, not a frequency estimator or
per-hit move-to-front policy.

There is no extra allocation, key/cell retain, cache-hit write, runtime counter,
C call or register convention. Array entries keep exactly their existing
owners during moves; the mirror adds none. Failure to allocate the original
polymorphic array still clears the monomorphic owner and selects GENERIC.
Promotion and shutdown clear the owners in the array, not the borrowed mirror.

Tests formerly assuming that the last array element is the newest layout now
inspect the primary. The feedback state fixture also checks that each newly
learned distinct layout becomes primary. Existing four-layout keyed bucket
ablation still proves all old layouts can hit, and prototype tests exercise
shared-cell aliasing/release. No semantic assertion or expected failure is
removed.

## White-box work reduction

Unscored, calibrated explicit handler counters use original 21-file bytecodes
and two fixed body executions, plus selected setup/teardown. Both ABIs give
the same distributions. These are path counts, not elapsed-time estimates.

| Suite / opcode | Old primary own hits | New primary own hits | Old polymorphic own hits | New polymorphic own hits |
|---|---:|---:|---:|---:|
| Gameboy get_field | 19573855 | 29065450 | 9491678 | 83 |
| Gameboy get_field2 | 3133053 | 4984064 | 1851011 | 0 |
| Gameboy put_field | 4192468 | 7200697 | 3008252 | 23 |
| Splay get_field | 550491 | 726728 | 785631 | 609394 |
| Splay put_field | 122005 | 178832 | 265128 | 208301 |

Own-hit sums and read recording misses are unchanged in these runs. This
separates fewer linear probes from an incorrect cache hit or repeated learning.
Gameboy's improvement has a matching reduction in actual executed cache work;
Splay's smaller path reduction does not imply a proportional speedup.

All library object members except quickjs.o remain byte-identical (the archive
symbol index also changes). Separately rebuilding the pre-change C core with
the same compiler flags reproduces the frozen parent's text bytes exactly in
both modes. There is no manual padding, address/order-file tuning or generated
handler modification. Changing C code naturally changes linked layout; the
measurements do not prove that layout contributes zero to timing differences.

## Correctness

Both native directed suites pass feedback/named/keyed/initial/transition/proto/
mega/cpool/bytecode/autoinit/decoder/ownership/getter/raw checks. Twelve ASan
runs cover feedback owners, prototypes and transitions in both ABIs with
default and zero quarantine. Native generated loads are not ASan-instrumented.
Full pinned test262 passes against the exact upstream failure bytes in ordinary,
cached and C modes: 19/52644 errors, 47 excluded, 903 skipped. Generation/audit
is not repeated for unchanged native objects; their byte identity is checked.

## Three-round non-PGO comparison

First, 36 serial isolated runs compare Splay/Gameboy/Typescript, with unchanged
checks and three rotating rounds per ABI/variant. Gameboy improves +4.83% in
ordinary mode and +5.49% cached, all paired rounds positive. Splay is -0.24% /
+0.45%; Typescript -0.55% / +0.81%. These are isolated suite scores.

The final full comparison has 18 serial processes: original, parent and
candidate, both native ABIs, three rotating rounds. PGO/LTO are off, AC power
is checked, caffeinate holds the machine awake, and no build/test/profile runs
overlap scoring. A separate earlier cohort was interrupted after an external
VS Code search storm (341 rg processes, 804.9% sampled CPU); its evidence is
preserved and the entire cohort is excluded. No sample of the accepted cohort
is removed. Its 326 process-watch observations find zero concurrent VS Code rg
processes, and its environment log records no sleep/wake event.

| Result | Ordinary vs parent | Cached vs parent |
|---|---:|---:|
| Full score, geometric mean | +0.80% | +0.18% |
| Throughput-only geometric mean | +0.97% | +0.21% |
| Gameboy | +4.94% | +5.11% |
| Typescript | +1.22% | +1.87% |
| Crypto | -0.04% | +1.14% |
| Splay throughput | +0.60% | -1.39% |
| Mandreel | +1.05% | -1.51% |

Full ordinary parent scores: 8489/8399/8442; candidate: 8530/8483/8520.
Cached parent: 8965/9103/8831; candidate: 9038/8924/8984. Cached total paired
changes are +0.81%, -1.97%, +1.73%: its small aggregate gain is not a stable
per-round speedup. Cached Splay has +1.10%, -5.68%, +0.55%, while Mandreel has
+0.23%, -2.64%, -2.08%; retain these limitations rather than masking them behind
the total. Gameboy, Typescript and cached Crypto improve in all full-suite
paired rounds. All per-case/raw samples are archived.

Against the same-batch original, cumulative full-score changes are +3.01% /
+0.45%, and throughput-only changes +3.38% / +1.05%. Gameboy is +3.47% / +0.23%
against original, recovering the earlier cached Gameboy gap. Cached Typescript
remains -4.22% against original, so the overall IC migration/performance goal
is still open. This stage does not claim all suite regressions are fixed.

**Decision: retain the cold publication policy and advance the stage baseline.**
The repeatable targeted gain, preserved exact correctness, unchanged hot code
and non-regressing aggregate support keeping it. Follow-up compiler metadata
work is isolated separately and is not included in these scores.

Complete scripts, hashes, calibration/path counts, correctness logs, interrupted
cohort evidence and all accepted score samples are in
[evidence/cold-primary-publication](evidence/cold-primary-publication/provenance.json).
Frozen ignored libraries/bytecodes referenced by the scripts are required to
reproduce the historical cohort.
