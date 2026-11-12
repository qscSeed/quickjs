# Native-call IR repair

Implementation candidate commits are staged separately; a source commit alone
does not advance the performance baseline:

| Commit | Change |
| --- | --- |
| cc6996a | Keep the borrowed/copied argument-buffer selection in SSA through initialization |
| 0236f0f | Reuse the root/child guard's parent-frame snapshot through no-C cleanup |
| 7953c06 | Refine the successful compact callee to OBJECT before decrement |
| d534f07 | Use the live callee's positive count to enable decrement/compare fusion |

Both plain and TOS backends share these descriptions. Frame layout, the eight
entry ABI lanes, SP/register commit templates, C runtime, GC policy and bytecode
format are unchanged. Handler O3, C O2, PGO off, LTO off, no static branch weights.
The reference is the 987b144/cd1d021 pre-native-frame batch; `before` is 86cdf5f
final native/frame IR. `final-full/after` is the three-fix candidate at 7953c06;
`live-full/after` is the subsequent fusion repair at d534f07.

## Correctness and machine evidence

The selected argument buffer is either borrowed argv or the retained copy in
the child frame. Initialization has no C boundary, so header/RC stores cannot
change which buffer must be installed in the VM register bank. An SSA merge
expresses that fact without a subsequent header reload.

The parent link is likewise immutable inside the no-C return region. Root/child
classification already loads it; restoration now uses that snapshot. Actual
destructors and capture-close operations end the region, and their separate
continuations reload the link. The snapshot is not carried across a C call.

Successful calls have an object callee, including C functions, bound functions
and proxies. Only initial compact call0..3 cleanup uses this fact. Error checking
precedes it; argument tags and post-destructor range cleanup remain generic.
Neither function ownership nor release ordering changes.

`machine-facts.json` contains real before/after disassembly for both modes:

| Machine operation | Before | After |
| --- | ---: | ---: |
| Frame-init argument-buffer header reload at commit | 1 | 0 |
| Root/child return parent-link loads | 2 | 1 |
| call0 callee tag load/test on successful cleanup | 1 / 1 | 0 / 0 |

In that first candidate the separate reference-count SUB/store/CMP remains.
Seven fixed-register commit MOVs and genuine SP/BL/RET boundaries remain.
This repair does not eliminate every instruction difference from handwritten
frame assembly. The object audit still reports zero ordinary C calls/returns
and seven separately declared native ABI return sites. No per-bytecode C call
or production instrumentation is added.

Final generated text in both modes is byte-for-byte identical to the measured
combined candidate, despite a later source formatting cleanup. Final artifact
source hashes are recorded independently in `builds/final.json` and checked by
`archive.py` against the committed source.

124 compiler/build/native audit tests pass, including standard LLVM profile
instrumentation and ABI mutation checks. Both modes pass raw bytecode 14,292;
calls 210 (ordinary-bytecode/base-constructor C fallbacks zero); differential
16,399/checksum 3225258874; TOS 1,738; bindings 56; numeric paths 40; protocols 64.
Extra tests pass ownership 421, interrupt/reentry/stack-limit 34, frame fallback
1,792, comparison 3,153, truthiness 122, indexed 149, constructors 40, and language,
closure, loop, bigint and builtin tests (builtin with --std).

The ownership suite adds 12 last-owner callee cases: temporary arrows, proxies
and bound-C functions at each arity 0..3. Marker finalizers verify that callee
ownership is consumed before argument ownership. Arrow/proxy cases return the
last argument and verify it stays live until the result is released. Arrows and
bound functions avoid prototype cycles delaying the intended RC finalization.
Existing unrelated async/rest integration failures are not claimed fixed.

## Experiments and rejected alternatives

All fixed-work micro measurements use five alternating rounds, 20 million
iterations and identical checksums. Values below are **CPU time changes**, where
negative means faster. Process and JS wall-time samples are retained too. These
are not Octane score changes or a direct measurement of total call overhead.

The first prototype reused the function-tag/fallback lanes after the fast guards
to carry bytecode and parent-frame pointers through SP allocation. It passes
correctness but introduces other register moves, materializes a constant tag and
changes layout. Its first cohort has call0 -3.24%, call1 +4.99%, missing arguments
+8.28%. In the subsequent four-variant cohort it has call0 -4.38%, missing +4.71%
and eight locals +4.53%. It is **not accepted**. Bytecode-only transfer also has
tradeoffs; its source/proof is retained. Production retains the original ABI.

Selecting only the argument-buffer SSA merge is more balanced in that cohort:
call0 -2.86%, call1 -1.42%, method3 -2.88%, missing -4.92%, eight locals -3.11%,
constructor -1.37%, loop +0.41%. Richards five-round median improves 2453 -> 2464
(+0.45%), still below the same-cohort reference 2503. That is a partial repair.

The subsequent five-variant micro cohort preserves the intermediate parent-only
and combined results:

| Case | Parent snapshot plus argv SSA | Combined three fixes |
| --- | ---: | ---: |
| Loop | +0.88% | +1.04% |
| call0 | -3.99% | -2.52% |
| call1 | -2.20% | -4.61% |
| method3 | -2.52% | +0.71% |
| Missing arguments | +4.42% | -5.11% |
| Eight locals | +0.21% | -8.38% |
| Constructor | +0.12% | +0.91% |

Layout and host sensitivity remain evident. These samples do not establish a
uniform percentage gain, and a simpler instruction sequence can still move
code in a way that changes other paths. All favorable and unfavorable samples
are retained; no padding or benchmark-specific tuning is accepted.

In the combined Richards cohort, five-round medians are reference 2440, before
2388, parent-only 2411 and combined 2437. Combined is +2.05% versus before and
-0.12% versus reference. Round-paired geometric improvement over before is
+1.38%, compared with +1.17% for reference. Background Chrome/WindowServer load
was observed during this cohort and absolute scores drift; near-reference is
supporting evidence, not a precise proof that all regression has disappeared.

The earlier GC observer found zero timed-loop GC events in all seven micro cases
for both original variants; this investigation does not alter GC thresholds.
It does not attribute the original full-suite SplayLatency decline to this call
repair, nor does it assume Crypto/PdfJS/RegExp all have the same cause.

## First full non-PGO validation

The final batch compares reference, before and after for both modes in two
forward/reverse rounds, using all 21 identical serialized Octane files and the
unmodified default suite timings. `final-full/` retains all 12 runs and every
metric. Official scores always include SplayLatency. `analysis.json` separately
labels the previously permitted latency exclusion as a normalized 16-metric
diagnostic, never as a replacement official score. Detailed results are computed
by `analyze.py`; two-round results are evidence from this batch, not an assertion
of a stable population-wide performance percentage.

| Mode | Reference median | Before median | Three-fix candidate median | Candidate vs before |
| --- | ---: | ---: | ---: | ---: |
| Plain | 7389 | 7509.5 | 7754.5 | +3.26% |
| TOS | 8373 | 8196 | 8119 | -0.94% |

The normalized 16-metric diagnostic excluding only SplayLatency is +3.44% plain,
-0.87% TOS against before. Thus GC latency alone cannot explain the new cached
loss, and this first candidate does **not** pass the cached performance gate.
Further stage/alignment comparisons follow; no stable baseline is promoted by
the earlier isolated Richards recovery.

## Stage/alignment controls and live-callee fusion

Three rotating rounds compare six cached variants in standard isolated suites.
`focused/` retains all raw measurements; positive values below mean higher scores.

| Suite | argv SSA | Parent plus argv | Three fixes | Three fixes, native align 16 | Native align 32 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Crypto | +0.49% | +0.49% | +2.20% | +0.75% | +1.33% |
| PdfJS | -0.28% | -0.38% | -1.40% | -0.19% | -1.22% |
| Richards | +0.45% | +0.62% | +0.49% | +1.07% | +0.87% |
| DeltaBlue | -0.56% | +0.64% | +0.73% | -0.56% | -0.21% |

The large first-full Crypto loss does not reproduce in isolation; this does not
prove that the original full decline was GC. Uniform alignment alone is not a
consistent improvement and is **not merged**. The private control changes only
standard LLVM function alignment, retaining algorithm/ABI and object audits.
Both aligned variants pass calls, codegen, fallback, constructors and protocols.

The further semantic refinement is stronger than the callee's tag: a successful
callee still has its caller-stack owner and hence a positive count. Its decref
can check equality to zero rather than <=0. Generic arguments, frame cleanup,
GC cleanup and destructor-resume paths keep <=0, including zero/negative counts.
The verifier restricts the new fact to initial compact-callee result roles and
the OBJECT tag. A negative verifier test rejects its use in generic releases.

LLVM now folds SUB/store/CMP/branch into SUBS/store/BEQ for both modes. The common
surviving-reference case falls through, and actual destruction is out of line.
`live-callee-*-machine.txt` records the emitted instructions. This is generated
from IR with no target-specific RC assembly, branch-weight metadata or LLVM patch.
125 compiler/audit/build tests and both modes' 421 ownership tests pass, together
with the full correctness smoke set described above.

Five fixed-work rounds give the following CPU-time changes versus the unrepaired
IR version; all checksums match. These are not standalone call-cost percentages.

| Case | Live-callee fusion repair |
| --- | ---: |
| Loop without calls | +0.15% |
| call0 | -3.94% |
| call1 | -0.99% |
| method3 | -3.90% |
| Missing arguments | -2.05% |
| Eight locals | -1.53% |
| Constructor | -0.36% |

`live-full/` is the second full non-PGO batch, two forward/reverse rounds for
before/after in both modes. `followup-analysis.json` retains official scores,
every metric and the separately labeled 16-metric diagnostic. Frozen libraries
and production C/GC policy remain unchanged. The final artifact's source hashes
are checked against committed d534f07, independent of its pre-commit build label.
The original three-fix candidate and all rejected variants remain archived.

| Mode | Before median | Final repair median | Official score change |
| --- | ---: | ---: | ---: |
| Plain | 7799.5 | 7730 | -0.89% |
| TOS | 8381.5 | 8406.5 | +0.30% |

The TOS normalized 16-metric diagnostic excluding only SplayLatency is +0.47%.
TOS Crypto is unchanged, PdfJS +0.05%, Richards +0.78%, DeltaBlue +2.20% and
SplayLatency -2.29%. The new candidate does not reproduce the earlier large
Crypto/PdfJS losses. These two-round overall changes are small and are not
promoted as a stable overall speedup.

Plain's two before NavierStokes scores are 7780/7772; after scores are 5736/7757.
Their medians yield a -13.24% metric change, dominating the plain overall loss.
Five rotating isolated rounds retain all samples and give before median 7757,
three-fix candidate 7749 (-0.10%) and final 7764 (+0.09%). The large decline does
not reproduce. Its cause is not retroactively established as GC or host load.
No NavierStokes sample is removed from the official full-suite results.
`primary-code-identity.json` separately verifies byte-for-byte identity of the
generated pre-native code region (plain 41,968 bytes, TOS 61,804 bytes); this is
not a claim of identical final linked layout or predictor/cache behavior.

Five ordinary-backend fixed-work rounds give CPU time changes: loop -1.08%,
call0 -2.84%, call1 -2.06%, method3 -2.02%, missing arguments +0.87%, eight locals
+3.50%, constructor -2.62%. Thus short calls improve in both modes, while niche
paths still have tradeoffs. The tests measure whole loops, not pure boundary
cycles. `additional-analysis.json` retains these and the NavierStokes recheck.
The implementation checkpoint advances to d534f07 with verified ownership and
ABI behavior; no assertion of a universal or stable aggregate speedup is made.

## Reproduction

Run from this worktree. Compile/smoke first, then run timings serially without
concurrent compilation or correctness jobs. Output directories must be fresh.
The unchanged-C gate rejects reuse if C/ABI input differs from e05db22.

```sh
python3 -m unittest discover -s tools/asmgen -p 'test_*.py'
python3 doc/asm/benchmarks/layered-migration-20261111/build.py .obj-native-repair/reproduce --artifact-root ../quickjs-llvm-handlers
python3 doc/asm/benchmarks/native-continuation-ir-20261112/extra.py .obj-native-repair/reproduce
python3 doc/asm/benchmarks/native-small-regressions-20261112/micro.py .obj-native-repair/reproduce-micro \
  --rounds 5 --iterations 20000000 \
  --variant before=.obj-native-ir/abi-final/tos/qjs \
  --variant after=.obj-native-repair/reproduce/tos/qjs
python3 tools/bench-asm-codegen.py .obj-native-repair/reproduce-full \
  --bytecode-dir ../quickjs-ic-bench/arm64-bytecode-20261108/bytecode \
  --rounds 2 --order alternate \
  --plain reference=.obj-reference-ir/verified/plain/runner \
  --plain before=.obj-native-ir/abi-final/plain/runner \
  --plain after=.obj-native-repair/reproduce/plain/runner \
  --cached reference_tos=.obj-reference-ir/verified/tos/runner \
  --cached before_tos=.obj-native-ir/abi-final/tos/runner \
  --cached after_tos=.obj-native-repair/reproduce/tos/runner
```

The archive scripts operate only on completed recordings and do not execute
benchmarks. `archive.py` is specific to the recorded artifact paths; `analyze.py`
can verify and recompute the committed archive independently. `logs.json.gz`
stores the exact raw stdout/stderr logs keyed by original relative file name.
Rejected entry sources are retained as text, and `source/accepted.patch` records
the first three source changes independently of documentation changes.
`source/live-callee.patch` records the subsequent fusion refinement.
