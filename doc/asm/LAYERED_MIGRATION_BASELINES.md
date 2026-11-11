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
| 130 | 57b0ade | branches and predicates | pending |
| 144 | c8920ed | checked cells and return control | pending |
| 168 | 5069965 | C results, iterators, suspension | pending |
| 189 | 2dc68c6 | service completions and invocation | pending |
| 189 | f5474be | compact primitive truthiness | pending |
| 193 | 783612b | closure/global bindings | pending |
| 201 | 0525894 | post updates, conversion, checks | pending |
| 203 | 0a56828 | receiver/environment objects | pending |
| 210 | fa0cf31 | class/spread/composite operands | pending |
| 215 | 29ca2b4 | atom resources and dispatch corrections | preserved candidate |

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
