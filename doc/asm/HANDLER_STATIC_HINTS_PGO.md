# Static branch hint / PGO comparison

Date: 2026-11-09. Candidate: `76de48f`, based on `375cb65`.
This experiment removes the generated handlers' hand-authored branch weights
and compares standard PGO against that unhinted baseline.

## Change and controls

`tools/asmgen/backend.py` comments out conversion of DSL `likely` annotations
into LLVM `2000:1` / `1:2000` weights. The annotations remain in semantic IR,
but they affect neither emitted branches nor their LLVM metadata. The compiler
manifest records `static_branch_hints: false`. This disables these generated
priors, not LLVM's own heuristics or existing C-runtime annotations.

Every performance binary is the **stack-top cached** interpreter. There are
four groups, rather than mixing cached and ordinary-storage performance:

| Group | Artificial weights | PGO |
| --- | --- | --- |
| `hinted` | Original 2000:1 priors | Off |
| `hinted_pgo` | Original priors | Previous matching Octane profile |
| `unhinted` | None | Off |
| `unhinted_pgo` | None | Fresh matching Octane profile |

The hinted groups are frozen binaries from the preceding accepted compiler
checkpoint; they are rerun in this experiment. The unhinted training executable
is rebuilt, run on the identical 21-file offline Octane input, and merged using
standard `llvm-profdata`. Its profile contains all 56 generated function
records, with 53 exercised. The C compilation flags and semantic services are
unchanged. Core `quickjs.o` text and the handwritten assembly-root text compare
byte-for-byte equal between corresponding hinted/unhinted builds.

Performance uses three serial rounds with rotating group order and frozen
binary/input hashes. No compilation or other test runs alongside measurement.
Battery/thermal state and all individual scores are retained. This is a local,
small-sample experiment, not a claim of application-wide speedup.

## Profile application and generated code

LLVM input for the unhinted module has zero `!prof` annotations and zero
`branch_weights` nodes. Optimized unprofiled IR still has zero weight nodes.
Optimized profile-use IR has **177** branch-weight nodes and entry counts on
all **56** generated functions. Thus PGO really consumes the fresh profile.

Comparison below uses each function's emitted native text bytes, including
its alignment padding, before final-link relocations. Exit targets are the
same semantic/ABI bridges in all groups. Each cached build contains 28 plain
input entries and 28 cached input entries; these are generated from the same
28 operation descriptions.

| Pair | Exact matches, all 56 entries | Exact matches, cached 28 entries | Total native text bytes |
| --- | ---: | ---: | --- |
| Hinted vs unhinted, no PGO | 39 | 20 | 7436 vs 7436 |
| Hinted PGO vs unhinted PGO | 54 | 28 | 7348 vs 7348 |
| Unhinted vs unhinted PGO | 15 | 8 | 7436 vs 7348 |

Without PGO, affected cached entries are `mod`, `and`, `or`, `xor`, `shl`,
`sar`, `shr`, `not`. With PGO, every cached entry is identical between the
hinted and unhinted builds; only ordinary-input `pow` and `shr` text differs.
This does not support the claim that those priors block PGO's cached-handler
code generation. It also does not mean PGO has no effect: relative to the
unhinted unprofiled build, PGO changes 41 of 56 function-text ranges, including
20 of the 28 cached entries.

A larger *relative* PGO gain after removing hints could come from weakening
the unprofiled baseline. The four-way comparison therefore reports both
relative gains and absolute PGO scores. It does not infer an improvement over
the previous PGO build merely from a larger percentage against a new baseline.

## Correctness

All 36 compiler tests pass, including a check that native input IR contains no
artificial profile metadata. Ordinary storage, cached storage and cached PGO
all pass 16,399 differential cases (checksum `3225258874`), 9,101 raw-bytecode
checks, 244 ownership checks, 34 interrupt checks, 210 JS-call checks and ten
upstream suites. Ordinary storage is a regression check, not a group in the
cached-only performance comparison.

The complete `test-asm` target retains the known default-C `for await` failure:
expected `next,close-start,close-end,after`, got `next,close-start,after`.
This target is not recorded as fully passing. Native object audits retain zero
handler calls/returns and validate inherited root-frame CFI. PGO still covers
only the 28 migrated operation descriptions, not the C runtime or remaining
handwritten handler families.

## Performance

All twelve runs pass validity checks: the expected score set is complete,
21 bytecode files are loaded, no benchmark source files are loaded, and every
runner exits zero. Higher Octane scores are better.

| Group | Three scores | Median | CV |
| --- | --- | ---: | ---: |
| `hinted` | 7895, 8070, 8113 | 8070 | 1.44% |
| `hinted_pgo` | 8015, 7914, 8110 | 8015 | 1.22% |
| `unhinted` | 7794, 7957, 7951 | 7951 | 1.17% |
| `unhinted_pgo` | 8020, 7954, 8268 | 8020 | 2.05% |

Using the ratio of three-round total-score medians, consistently with the
previous reports:

- PGO versus unprofiled **without hints**: **+0.87%** (8020 / 7951).
- PGO versus unprofiled **with hints**: **-0.68%** (8015 / 8070).
- Removing hints without PGO: **-1.47%** (7951 / 8070).
- Unhinted PGO versus hinted PGO: **+0.06%** (8020 / 8015).

Removing the priors changes the baseline enough to change the sign of the
observed relative PGO increment. It does not produce a clearly faster final
PGO build: both absolute PGO medians are essentially equal, and every cached
entry's generated text is identical between those PGO builds. Thus this
experiment does not support the hypothesis that the static weights prevented
LLVM from generating faster cached-handler PGO code.

Component medians are mixed. Compared with unhinted unprofiled code, unhinted
PGO improves zlib **7.50%**, Crypto **4.40%**, and SplayLatency **8.36%**, while
Box2D regresses **1.53%**, Typescript **1.15%**, and CodeLoad **1.02%**. Removing
hints without PGO regresses zlib **6.34%** and Crypto **5.63%**. Those workloads'
heavy use of bitwise operations is consistent with the changed `and/or/xor`
entry code, but this is an inference, not a measured per-handler attribution.

Do not read the +0.87% as an established speedup. The unhinted PGO total-score
CV is **2.05%**, larger than the median difference, and the paired round changes
are approximately **+2.90%, -0.04%, +3.99%**. Other groups also vary. The
measurement ran on battery (63% at start, 57% at end); no thermal warning was
reported, but CPU frequency/core placement was not fixed. Three local samples
cannot isolate small effects reliably. The code-equality and profile-use
checks establish the compilation facts more strongly than the score ratios
establish a small performance effect.

The backend remains with artificial weights commented out as requested.
This is an ablation checkpoint, not a decision that the unhinted unprofiled
configuration is the best production default.


## Evidence

[Raw evidence](benchmarks/handler-nohint-pgo-20261109/README.md) records code
comparisons, proof of applied profile metadata, correctness logs, profile
training provenance, frozen controls and per-run/per-suite benchmark scores.
