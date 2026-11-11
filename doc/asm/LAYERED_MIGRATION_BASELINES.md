# Layered migration baselines

The accepted starting point is the 96-description O3, non-PGO interpreter
(`e05db22`, native code unchanged from the retained O3 benchmark builds).
The purpose of each migration batch is an independently reviewable commit
baseline. Correctness alone does not accept a batch with a measured performance
regression. Later migration candidates remain preserved in the original
`refactor/aarch64-llvm-handlers` worktree while this repair branch advances
one verified layer at a time.

The repair worktree is `quickjs-llvm-baselines`, branch
`refactor/aarch64-llvm-baselines`. Its HEAD stays at the accepted baseline;
the next original migration is applied without committing, tested, repaired
if needed, and committed only after the baseline gate is satisfied.

| Descriptions | Original candidate | Migration | Repair status |
|---:|---|---|---|
| 96 | e05db22 | accepted starting code | accepted |
| 117 | 2fe7a79 | stack operations and short BigInt | accepted repaired baseline; small plain delta retained for cumulative recheck |
| 130 | 57b0ade | branches and predicates | accepted repaired baseline; -0.11% plain / -0.06% cached vs parent |
| 144 | c8920ed | checked cells and return control | accepted; cached -0.06%, plain comparison has baseline drift |
| 168 | 5069965 | C results, iterators, suspension | accepted; -0.13% plain / +2.43% cached vs original96 |
| 189 | 2dc68c6 | service completions and invocation | accepted with private call dispatch; +0.99% / -0.19% vs parent |
| 189 | f5474be | compact primitive truthiness | superseded by the repaired 130 branch layer |
| 193 | 783612b | closure/global bindings | accepted repaired baseline; -0.27% / +0.25% vs parent |
| 201 | 0525894 | post updates, conversion, checks | accepted; -0.24% / +0.34% vs193, zlib context sensitivity retained |
| 203 | 0a56828 | receiver/environment objects | diagnostic checkpoint; included in accepted 201→215 batch |
| 210 | fa0cf31 | class/spread/composite operands | diagnostic checkpoint; included in accepted 201→215 batch |
| 215 | 29ca2b4 | atom resources and dispatch corrections | accepted 14-description batch; +0.08% / +0.40% vs 201 |

## Gate and measurement

Use correctness smoke and compiler/native-ABI checks for a candidate. Time
frozen binaries serially with O3 handlers, C O2, no PGO and no LTO. Start with
two alternate-order Octane rounds in both plain and TOS modes against the
accepted parent. Keep every run. Investigate reproducible regressions before
committing; add only the rounds or affected-suite checks needed to distinguish
small changes from noise. No build/test load runs during accepted timing.
Read-only analysis and preparation may continue during timing.

The initial 96 versus 117 comparison reuses the exact historical libraries,
and builds all runners from the same unchanged bytecode-runner source. The
C core native text hashes are identical in both libraries and both modes:
`a2be114d34753dde06a688e049c0982948cbe6732f064b22677cc7708f7aeafc`.
This isolates the first migration's generated/assembly handlers and layout.
Evidence and binary hashes are staged under `.obj-layered`; accepted evidence
will be retained with the repair commit.

The old 168/210 aggregate experiments are diagnostic evidence, not accepted
repaired baselines. They do not identify the first regression: 117, 130 and
144 were not individually timed before this audit.

## Layer 117 initial diagnosis and repair candidate

Original two-round scores are plain base [7807,7777], layer [7755,7756]:
medians 7792/7755.5 (-0.47%). Cached base [7569,8195], layer [8254,7526]:
medians 7882/7890 (+0.10%), with CV 5.62%/6.52%, insufficient for a stable
cached-direction claim. These are retained as the original layer evidence.

The stack-map lowering rewrote original cells even when the output stayed in
place, repeated operand loads after retain-counter writes, and separated a
one-value append store from its VM-SP update. The repair candidate derives
changed cells directly from the shared stack map, snapshots live operands
within each no-call IR region, and uses the existing audited post-index commit
for one-value appends. A cached top's stale reserved cell is still written when
required. Destruction resumes reload only surviving owners.

The ordinary dup hot path loses its redundant original-cell STP and separate
SP add. Native tests reject a write to that now-readonly original cell and
verify the append writeback. Both modes pass 12,557 raw checks, 16,399
differential cases (checksum 3225258874), 210 call checks and directed smoke;
all 67 compiler checks pass. The repaired full-run medians are 7429.5/7370 (-0.80%) plain and
7531.5/7314.5 (-2.88%) cached. The same baseline falls 9.60% plain and
6.69% cached between rounds, so these small candidate deltas are not a stable
causal estimate. Every original run is retained.

A second diagnostic pairs both versions within each isolated, unchanged Octane
suite in forward/reverse order. All 21 bytecode files still load and all 17
throughput/latency results are retained. The geometric mean of per-result
medians changes -0.39% plain and +1.03% cached. This is explicitly **not** a
full-run Octane score: suite isolation changes cross-suite heap history. The
small plain loss is not claimed to be an improvement or conclusively zero;
it remains a cumulative-check watch item. Cached regression from the full-run
batch is not reproduced. The first repaired layer is accepted on correctness,
removal of verified redundant operations, and absence of a reproducible large
regression. Later checkpoints must also compare against the original 96 anchor
so small losses cannot silently accumulate.

[All measurements, proof and smoke](benchmarks/layered-migration-20261111/layer117/proof.json).
The repair changes no C runtime, enables no PGO/LTO/static priors and adds no
per-bytecode calls. The 210-layer -9.21%/-5.02% regression is **not** declared
fixed by accepting this first layer.


## Layer 130: preserve bytecode branch control flow

The first candidate restores compact int/bool guards, immutable plain operand
snapshots, register-preserving cached complex entries, signed i64 branch-offset
loads and fallthrough non-expired polling. Despite smaller primary functions,
its complete first full-run round regresses 7133 -> 6509 (-8.75%) plain and
7632 -> 7227 (-5.31%) cached. The failed candidate timing was stopped before
repeating its second round; all four complete runs and the stop reason remain
retained. It is not an accepted baseline.

The descriptor selected a relative PC displacement as a value. LLVM emits CSEL /
CSINC, introducing a condition-to-next-PC dependency and removing the conditional
branch history before indirect dispatch. The repair models the bytecode branch
as two CFG exits with independent audited dispatch tails. Only the taken path
loads its signed displacement; fallthrough advances PC by an immediate. Reference
release and destruction retain their original before-PC-update ordering. Native
checks require two actual BR x9 sites and reject conditional-select instructions
in both ordinary/cached primary functions. No LLVM modification or extra C calls.

Two reverse-order Richards diagnostic rounds compare the same parent, selected-PC
candidate and split-CFG candidate. Medians plain: 1966 / 1743 / 1972.5; cached:
2307 / 1980.5 / 2273.5. Split recovers 13.17% / 14.79% versus the selected-PC
candidate and is +0.33% / -1.45% versus parent. These combined changes establish
a branch-shape issue; they do not separately quantify data-dependency versus
indirect-predictor contributions.

The final full-run two-round medians are plain 7038.5 / 7030.5 (-0.11%),
parent [7061,7016], split [6965,7096]; cached 7507.5 / 7503 (-0.06%), parent
[7492,7523], split [7428,7578]. Both modes reverse the small delta's sign across
rounds. The large branch-shape regression is resolved at this layer, which is
accepted; this does not yet certify the later 210-description aggregate.
[Complete evidence](benchmarks/layered-migration-20261111/layer130/130-split-proof.json).

Both split modes pass 13,478 raw checks, 16,399 differential cases (checksum
3225258874), 210 calls with zero ordinary-bytecode C fallback and directed smoke.
All 73 compiler/native-ABI checks pass, including instrumented Mach-O/ELF builds.


## Layer 144: checked cells and return control

Replayed on the accepted 130 split-CFG branch. All 76 compiler checks pass,
including actual split-branch/ownership tests and frame-control audits in
instrumented Mach-O/ELF. Both modes pass 13,606 raw checks, 16,399 differential
cases (checksum 3225258874), 210 calls without ordinary-bytecode C fallback,
and the directed TOS/numeric/bindings smoke.

Two-round full medians: plain parent 7453.5, layer 7805 (+4.72%); cached
8337 / 8332 (-0.06%). Plain parent scores [7038,7869] drift +11.81% across
rounds, while candidate [7767,7843] stays close; the second adjacent plain
comparison is -0.33%. The positive plain median is **not** attributed as a
code improvement. There is no reproducible substantial regression to repair
at this layer. It is accepted, with a same-batch original-96 cumulative check
at 168 to control baseline drift. No new performance-specific code changes
were needed beyond preserving the prior repaired lowering.
[Proof and all timing](benchmarks/layered-migration-20261111/layer144/proof.json).


## Layer 168: C results, iterators and suspension

Replayed on the accepted 144 layer, preserving repaired stack maps, split bytecode
branches and both complex-truthiness storage ABIs. C-result continuation detection
now explicitly excludes stack/complex-truthiness entry ABIs; value/status/stack
service continuations still receive their declared C result and native audits.
All 81 compiler checks and both modes' 13,606 raw checks / differential / directed
smoke pass. The unchanged-C source gate still passes. A two-round same-batch
comparison includes original 96, accepted 144 and candidate 168 in both modes;
the complete medians are:

| Mode | Original 96 | Accepted 144 | Candidate 168 | vs parent | vs original96 |
|---|---:|---:|---:|---:|---:|
| plain | 7825 | 7826.5 | 7814.5 | -0.15% | -0.13% |
| cached | 8139.5 | 8289 | 8337 | +0.58% | +2.43% |

Scores: original plain [7799,7851], parent [7862,7791], candidate [7819,7810];
original cached [8103,8176], parent [8306,8272], candidate [8346,8328]. The old
cached -5.96% 168 result is not reproduced after the earlier repairs; no
cumulative large loss versus96 remains through this layer. Accept168. The
later 189..215 candidates still require their own gates.
[Full evidence](benchmarks/layered-migration-20261111/layer168/proof.json).


## Layer 189: multi-owner completions and call guards

The original per-kind invocation template merged call/call0..3 return dispatch
sites. Before acceptance this layer restores per-opcode fast, slow and resume
sites from one shared source template. Actual root-object instructions confirm
six distinct BR x9 return sites for call/call_method/call0..3. Existing frame and
C algorithms stay intact, with no new per-bytecode C dispatch call. Compact
truthiness from original f5474be was already superseded by the repaired130;
its historical documentation is retained without replaying its code.

All 84 compiler/native checks pass, including the six-site check, as do both
modes' 13,644 raw / 16,399 differential / 210 call and directed smoke checks.
Native counts are 243 plain functions (54 continuations), 437 cache/plain
functions (59 continuations, including five cached-only complex entries).

Two full alternate-order rounds: plain parent [7757,7760] median7758.5,
candidate [7815,7856] median7835.5 (+0.99%). Cached parent [8305,8317] median8311,
candidate [8314,8276] median8295 (-0.19%), with the small sign reversing between
rounds. Accept189. No separate performance benefit is attributed specifically
to the private-site correction; this experiment compares the whole layer.
[All evidence](benchmarks/layered-migration-20261111/layer189/proof.json).

## Remaining small-layer measurement cohort

For 193/201/203/210/215, freeze each source revision and run compiler/native and
correctness smoke before timing. Keep Git HEAD at accepted189 while candidates
are prepared. Compare all frozen variants serially in one alternate-order cohort,
including the original96 anchor. Each layer is still assessed against its
adjacent parent. Restore exact validated source snapshots and commit in order
only after those comparisons pass. A regression blocks that baseline; fixing a
layer requires rebuilding affected descendants and repeating affected timing.
This batches measurement setup without accepting an unvalidated code baseline.


## Layer 193: closure/global bindings

Reference-first getter CFG allows LLVM to form paired reads and eliminate
redundant TDZ/reference checks. C closure indices bind directly in x1. Only
branches which need another semantic service rematerialize the immutable u16
operand at PC-2; ordinary cell assignment never saves/reloads an unused index
around metadata lookup. Existing C algorithms and call counts remain unchanged.
The native audit/mutation checks enforce the index read offset and paired getter
shape. Volatile/forced-pair experiments were discarded for lack of benefit.

All 88 compiler/native checks pass, with both modes' 13,644 raw / 16,399
differential / 210 call checks and directed smoke. Source hashes match the
frozen binaries. Two full alternate-order rounds compare all later candidates
without accepting them: parent189 plain [7839,7836],193 [7836,7797] medians
7837.5/7816.5 (-0.27%); cached parent [8357,8310],193 [8358,8350] medians
8333.5/8354 (+0.25%). Versus the same-batch96 anchor,193 is +0.17% plain
and +1.80% cached. Small deltas are descriptive, not claimed significant gains.

The final isolated repair checks give plain Mandreel -0.44%, its latency
+1.32%, and zlib -0.15% versus189, after the earlier repeated 2–4% losses.
Accept193. Later 201/203/210/215 correctness and total scores do not by
themselves accept their per-suite regressions; those layers remain pending.
[Binding repair and rejected experiments](benchmarks/layered-migration-20261111/layer193/README.md).
[All 28 whole-run samples and per-suite review](benchmarks/layered-migration-20261111/repaired-cohort/comparison.md).


## Layer 201: conversion, post updates and fixed checks

The unchanged repaired201 product passes all 91 compiler/native checks. Added
48 direct post-update cases verify the old/new numeric stack values, exact
PC/SP, int32 boundaries/overflow and a poisoned slot primed through get_arg0.
Both modes now pass 13,980 raw checks and the differential/call/directed smoke.
The whole runner __text in both modes is byte-identical to the timed 201 binary,
so the additional tests require no redundant performance rerun.

Whole-suite medians versus 193 are plain 7798/7816.5 (-0.24%) and cached
8382/8354 (+0.34%). The cached zlib full-run -2.25% flag was investigated
instead of ignored. Isolating the same suite changes the result to +1.74%
for the unchanged 201 binary versus 193; restoring handwritten stack output
for post updates is -0.96% versus the current 201 binary. That candidate's
new kept-owner publication is correct but has no demonstrated performance
advantage, so both it and the environment storage-policy experiment are
rejected. The 48 directed correctness cases are retained and pass with the
existing result storage.

Accept 201 with the zlib cross-suite/launch sensitivity explicitly retained
for the later cumulative anchor check. This does not claim that the full-run
subtest loss did not occur or establish its physical cause. Later 203/210
remain pending, including plain DeltaBlue's repeat loss.
[Proof](benchmarks/layered-migration-20261111/layer201/proof.json),
[all focused repeats](benchmarks/layered-migration-20261111/storage-and-layout-focus/zlib/summary.json).


## Layer 215: one 14-description validated batch after 201

Environment receivers, class/composite operands and linear atom resources are
accepted together. 203/210 remain diagnostic checkpoints, not intermediate
accepted commits. Their source snapshots and every whole/isolated timing remain
reviewable. Follow-up showed substantial context sensitivity in Box2D, Splay
latency, zlib and Typescript; proposed storage-policy and forced-pair changes
had no consistent benefit and were discarded. No extra native padding, static
branch weights, PGO or LTO is used to chase a particular sample.

The full two-round median scores are:

| Mode | Original 96 | Parent 201 | Final 215 | vs 201 | vs 96 |
|---|---:|---:|---:|---:|---:|
| plain | 7803 | 7798 | 7804 | +0.08% | +0.01% |
| cached | 8206 | 8382 | 8415.5 | +0.40% | +2.55% |

Scores retain all 28 samples. The earlier 9.21% plain/5.02% cached cumulative
regressions are not reproduced; sub-percent differences are not claimed as
significant gains. Full-run per-suite losses are retained rather than replaced
with the isolated follow-up results. See the explicit limitations and decisions
in [FOLLOWUP](benchmarks/layered-migration-20261111/FOLLOWUP.md).

Final source preserves all earlier stack-map, split-PC-branch, complex-truthiness,
private-invocation and binding fixes. The unchanged 97-check compiler/native
source passed before timing. After carrying forward 48 direct post-update cases
and 20 atom-resource scenarios, both modes pass 14,200 raw/16,399 differential
(checksum 3225258874)/210 JS-call checks, zero ordinary-bytecode C fallbacks,
and directed smoke. The rebuilt runner's non-DWARF sections match the timed
runner byte-for-byte in both modes, including relocated code, constants, function
pointers and unwind tables. Added correctness tests require no redundant timing.

Accept 215/250. The remaining 35 descriptions and the source-only 217 draft have
not been promoted; further migration starts from this verified baseline.
[Final proof](benchmarks/layered-migration-20261111/layer215/proof.json),
[all-section equality](benchmarks/layered-migration-20261111/layer215/unchanged-runner-sections.json).
