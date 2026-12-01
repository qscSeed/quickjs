# Getter regression: ordinary data-property classification

The cached Gameboy decline after getter direct invocation has a concrete hot-path cost. LLVM O3 folded the ordinary-property test and the nested GETSET test into a multi-case classification, putting the getter check before the ordinary-data read. A typical successful `get_field/get_field2` changed from LSR + CBNZ (two instructions) to AND + MOV + CMP + B.eq + CBNZ (five instructions). The ordinary read still stays in IR and never calls C; the regression is extra classification on this existing fast path. [classification.txt](classification.txt) records the emitted sequences.

## Counted work

The original Gameboy workload functions and serialized input files remain unchanged. Diagnostic run.js.qbc selects deterministic counts of 0, 1 or 12 iterations; zero iterations still performs suite setup/teardown. Untimed volatile IR probes count descriptor results and the new selected-getter entries. Subtracting the zero-iteration run isolates work from loading/setup/reporting. Counters change code generation and their timings are excluded.

Both ABIs produce the same work counts over 12 iterations:

| Event | Count |
|---|---:|
| Ordinary get_field/get_field2 reads, including extended lookup | 187,409,602 |
| New selected-getter entry invocations | 0 |
| Intrinsic TypedArray length hits | 12,656,943 |
| Predicted extra ordinary-classification instructions (3 × reads) | 562,228,806 |

Thus this Gameboy work does not enter the newly optimized generic getter invocation path, while roughly 15.62 million ordinary named-property reads per game each pay three extra instructions and one extra conditional branch. This does not claim the workload has no getters through any other API; the counter scope is the new IR-selected invocation entries.

## Unmodified-image fixed-work counters

Six balanced process pairs per ABI compare frozen 66b5564 and 4fee98f executable images, with 12 deterministic Gameboy iterations. Only driver bytecode changes. Phase elapsed time excludes module loading and teardown; macOS time -l instructions/cycles include the whole child process. Each run passes the original Gameboy state checks. All samples are retained.

| ABI | Retired instructions | CPU cycles | Phase elapsed | Derived cycles/instruction |
|---|---:|---:|---:|---:|
| plain | +2.04% | -0.51% | -0.40% | -2.49% |
| tos | +2.11% | +3.22% | +3.40% | +1.09% |

The cached retired-instruction increase is +2.106% (exploratory paired log-t 95% interval +2.100% to +2.111%). Its phase time rises +3.399% (+2.574% to +4.230%). The predicted extra 562.23 million instructions closely matches the observed increase of roughly 563 million; startup and other code-generation differences prevent exact equality.

The ordinary interpreter also executes more instructions. In this cohort its improved aggregate instructions-per-cycle offsets that cost, while cached execution has both additional instructions and a slightly higher cycles/instruction ratio. This explains why a small ordinary gain is not evidence that the added classification was free. The counters do not identify a particular front-end stall, cache miss or branch-misprediction event. More instruction/branch work consuming cached execution’s throughput advantage is an inference consistent with the measurements, not a measured stall breakdown.

## Counterfactual without moving code

A diagnostic copy of each final executable restores the two-instruction data-property guard in place. Incoming branches skip the three extra instructions, an existing instruction becomes LSR, and the existing CBNZ remains. Special descriptors in these patched handlers use the old C semantic path; counted Gameboy work has no new getter-entry calls. No function, data section or existing instruction address moves. Symbol tables are verified identical, and only the recorded instruction words plus the ad-hoc signature change. Patched CLI images pass 226 accessor checks and the 16,399-case bytecode differential. These images are never production builds.

In a separate three-pair cached fixed-work cohort, this in-place ablation removes 2.053% retired instructions, with phase time -1.364% and cycles -1.526% against the regressed image. Its exploratory elapsed interval [-2.796%, +0.090%] crosses zero, so the point estimate alone does not establish the exact time cost. The instruction result and fixed addresses demonstrate that added executed work exists independently of global code placement. Raw patch proof and all samples are retained.

A separate compiler-only barrier diagnostic removed most extra instructions but made ordinary data take a different branch and did not recover cached cycles. Therefore instruction count alone is not a full timing model, and an isolated barrier is not the accepted fix.

## Source fix: isolate special descriptors

Commit `3a5037e` keeps `get_field/get_field2` ordinary-property classification and direct slot reads local. Only nonordinary descriptors jump to a separate typed IR continuation carrying the descriptor flags and actual value slot. The cold continuation handles GETSET, retains the selected getter before callbacks, and uses the existing JS/native getter entries. It never repeats property lookup for a selected getter. Other special kinds retain their existing semantic fallback.

The TypedArray intrinsic specialization remains. The fix does not add normal-path C calls, branch weights, padding, order files, register changes or address tuning. The emitted ordinary guard is again LSR + CBNZ. The verifier checks descriptor origin and receiver ownership, and a regression test checks that GETSET classification is absent from the primary ordinary-property handler.

In the final three-pair cached fixed-work cohort, the source fix changes retired instructions by +0.001% against length-only (interval -0.026% to +0.028%); against the regressed getter image it reduces instructions 2.060%, cycles 2.409%, and phase time 2.205% (elapsed interval -4.029% to -0.347%). Its phase time against length-only is -0.620%, with an interval crossing zero. Thus the instruction expansion is eliminated and time returns to approximately the length-only baseline. Ordinary timings in this final cohort contain an anomalous first length-only sample (159,833 µs versus the later 108,833/108,500 µs, with 2,232 involuntary switches versus 362/310); those samples remain archived and are not claimed as an optimization gain.

## Original adaptive Gameboy acceptance

Three serial rounds compare length-only, the regressed getter implementation, and the fix through the original suite/filter, with unmodified adaptive iteration counts and score formula. All 18 runs pass and load the same 21 original serialized files. C O2, handlers O3, PGO/LTO off. No build or profiler overlaps timings.

| Cached version | Three scores | Geometric mean |
|---|---|---:|
| Length only | 27885 / 27966 / 27993 | 27948.0 |
| Getter before fix | 27229 / 27229 / 27306 | 27254.6 |
| Getter fixed | 27699 / 28075 / 28184 | 27985.2 |

The fix improves cached score **+2.68%** over the regressed implementation and is **+0.13%** against length-only. All three cached fixed/getter pairs improve. Ordinary scores include a severe first length-only low sample (11810 versus 23986/24207), so its +27.18% aggregate is not treated as a valid performance gain; all raw values are preserved.

## Getter benefit and validation

A separate six-pair fixed-work micro cohort still shows JS getter improvements of approximately 40–44% against the pre-length/pre-getter faa2a2e implementation. This confirms that isolating the classification preserves the direct-invocation optimization.

| Micro workload | Ordinary elapsed | Cached elapsed |
|---|---:|---:|
| taLength | -45.16% | -47.37% |
| arrayLength | -0.05% | +4.38% |
| ownGetter | -40.38% | -43.16% |
| protoGetter | -41.10% | -44.39% |
| CGetter | -12.88% | -8.27% |
| dataField | +0.06% | +1.58% |

The cached Array.length control remains +4.38% versus the pre-length implementation (interval +1.28% to +7.56%); this comparison includes the earlier length specialization and is not evidence that every untouched operation exactly matches the original interpreter. It is retained as a separate limitation. Ordinary and cached data-field control intervals cross zero. No additional layout tuning is applied.

All 175 generator/build/frame tests pass, including profile-instrumented and ELF objects. Both ABIs pass 226 accessor semantic cases, 235 getter owner/frame cases including successful/aborting polls, descriptor deletion during polling, forced GC and stack overflow, 61 prototype checks, 469 JS-call checks and 421 ownership checks. Their existing bytecode differential remains 16,399 cases/checksum 3225258874; builtin/frame/apply smoke checks also pass. Final object audits report zero normal calls (691 ordinary and 951 cached generated functions).

[measurements.json](measurements.json) contains all cohorts, exact work counts, hashes, counterfactual patch proof and audits. [logs](logs) contains the unfiltered raw timing/counter/test outputs. Scripts retain original ignored artifact locations and the experiment’s fixed inputs.
