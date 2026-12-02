# Compact primary feedback: rejected transitional experiment

Runtime remains `db57c0d` (checkpoint `99cc490`); accepted original performance
baseline remains `68a1166`. The broader inventory is in
[SUITE-REVIEW.md](SUITE-REVIEW.md). This experiment targeted its high own-field
hit rates in Splay and EarleyBoyer. It is archived and reverted, not a new
performance baseline or a completed compact-feedback representation.

## Representation and proofs

Introduce a dense 16-byte primary view per feedback site: shape identity plus
`property_index << 32 | fast_guard`. Named ordinary own loads/stores compare
the same receiver shape and packed class/kind, then extract the index from
the loaded word. Unsupported kinds and failed matches continue through the
existing 64-byte cold site and its unchanged polymorphic/shared-cache logic.
The hot mirror retains no atom, object, value or validity cell. Publication
refreshes it centrally; clearing invalidates it before releasing cold owners.

This is deliberately a transitional mirror, not a memory reduction: allocation
grows from `24 + 64*N` to `32 + 80*N` bytes. The cold directory moves behind a
pointer, and cold paths pay an extra pointer load. A failed compact probe can
repeat the old primary probe. Bytecode serialization remains V6; only the
private generated layout ABI changes, from 10 to 11, in the archived candidate.

The typed IR distinguishes primary records from cold slots. Its verifier keeps
nonzero shape, feedback bounds, exact class/kind, receiver rooting and ownership
proofs. It rejects wrong strides/offsets, forged words and cross-kind pointer
casts. The new `ic_primary_slot` uses ordinary LLVM memory operations and the
existing retain/store completion. There are no new reserved registers, assembly
memory operations or per-bytecode C calls.

## Emitted work and limitations

The cached named-read prefix uses a 16-byte scaled address and reads the compact
shape/word. The extracted index replaces a metadata index load. LLVM emits two
separate loads, not an LDP. The entire handler grows because the old fallback
remains: cached get_field is 213 -> 242 instructions, get_field2 202 -> 227,
get_length 228 -> 257, and put_field 381 -> 424. Selected native IC continuations,
call2, return, frame return and argument/closure-load controls have identical
normalized instruction sequences and local targets. These are static code
counts, not dynamic instruction or cache-miss measurements.

Larger code, extra cold work and extra allocation are concrete costs of this
implementation. The measurements below do not isolate how much each contributes
to a score change. Do not claim a proven instruction-cache, GC or code-position
cause, or conclude that a genuinely compact replacement must also lose.

## Correctness validation

All 200 candidate generator tests pass. Directed tests in both native ABIs cover
named/keyed loads and stores, weak/prototype invalidation, transitions, shared
cache, getters, ownership, bytecode and raw execution. The dedicated primary
fixture passes 74 checks per native mode, including publication, replacement,
promotion, kind fallback and real load/store hits while the cold shape is
temporarily disabled. The named OOM fixture drains the actual new allocation
size; its first stale-size failure is preserved in the evidence.

Final rebuilt native variants and the C control rerun primary/named/feedback/
bytecode tests. Both sets of 21 regenerated suite bytecodes are byte-identical
to their frozen inputs. ASan runs the primary fixture in both native modes,
with default and disabled quarantine; generated native loads themselves are
not ASan-instrumented. Fresh standard handler PGO generation, training, merge
and use passes semantic smoke checks; these are not PGO performance scores.

All three pinned full test262 modes have exact upstream error bytes:
19/52644 errors, 47 excluded, 903 skipped. No expectations or exclusions change.
Separate counter builds preserve native ABI/frame/CFI/object audits and pass
all 16 known-event calibrations, including actual compact-primary hits. No
new broad-suite counter inventory is claimed for this candidate.

## Preliminary performance decision

Three rotating rounds compare the frozen retained parent against the candidate,
ordinary and cached, using original isolated suite bodies, checks and scoring.
All 24 scored processes are serial, non-PGO/non-LTO, on AC, with temporary
caffeinate assertions and no observed sleep/wake event. Builds, tests and
profiles finish before timing. Source hashes remain unchanged during timing.
Positive change below means a higher score. Means are geometric.

| Suite | Ordinary parent | Ordinary candidate | Change | Cached parent | Cached candidate | Change |
|---|---:|---:|---:|---:|---:|---:|
| Splay throughput | 10156.28 | 10167.27 | +0.108% | 10544.99 | 10425.16 | -1.136% |
| EarleyBoyer | 5870.57 | 5852.30 | -0.311% | 6277.58 | 6112.91 | -2.623% |

Cached throughput declines in every same-round pair for both suites. Preserve
all three samples, including the larger final EarleyBoyer difference. Splay
latency scores also remain in the raw results; do not conflate them with its
throughput. These targeted results do not support promoting the candidate, so
there is no additional full Octane run for it.

The separate 12-case micro cohort keeps its fixed arithmetic prelude, per-case
warmup, eight-million-operation loops and checksums. Its first ordinary parent
process is anomalous across early cases: mono 46.992 ns versus later parent
18.883/18.414 ns; keyed and prototype reads show similar changes. Preserve it,
but do not call the resulting roughly 26% ordinary aggregate reduction a
compact-metadata gain. Cached mono elapsed time changes -0.754%, prototype
method +3.262%, named store -0.784%, and empty-call control +0.043%; these local
results do not outweigh the targeted suite regressions.

## Retained state and next acceptance gate

[Evidence](evidence/hot-primary/validation.json) preserves scripts, early and
final logs, every scored sample, environment records, instruction comparisons,
counter calibrations and the complete zero-context candidate patch. Patch
replay against `99cc490` reproduces all 16 changed source files exactly.

Production sources are restored. The retained generator suite has 199 tests;
regeneration in both ABIs matches frozen parent IR, object and assembly
bytes. The canonical feedback fixture passes 205 checks in each native mode
and the C control. The overall IC correctness/performance objective remains open, including
original-relative cached Gameboy/Typescript/Splay deficits. A future compact
design should replace the common 64-byte representation and materialize rich
data only when required, rather than permanently adding a second mirror. It
still needs the same guard, lifetime, OOM and ABI proofs plus a new coherent
performance batch; this experiment does not establish its benefit in advance.
