# Small native-frame IR regressions

This investigation compares the cached 987b144/cd1d021 reference artifacts with
the final 86cdf5f native/frame IR artifacts. The working HEAD during measurements
is 2bf5396 (documentation only after 86cdf5f). Handler optimization is O3, shared C
runtime O2, no PGO or LTO. Production implementation and GC policy are unchanged.
All alternative implementations below are private diagnostic builds, not fixes.

## Evidence of a small real cost

Fixed-work tests run 20 million iterations per fresh process, five rounds with
forward/reverse variant order and rotating case order. Every sample is retained;
checksums agree. The table reports process CPU time increases, not score changes.
Process CPU includes startup; the long loops dominate. JS wall time and process
wall time are also archived. The 500,000-iteration pilot is exploratory only.

| Case | First cohort before/after CPU ms | Time change | Other cohorts |
| --- | ---: | ---: | --- |
| Loop without JS calls | 151.40 / 151.13 | -0.18% | -1.42%, -0.35% |
| Empty zero-argument call | 235.66 / 241.23 | +2.36% | +3.63%, +3.37% |
| Three-argument method | 326.65 / 332.39 | +1.76% | +2.56%, +1.83% |
| Missing arguments | 373.36 / 365.08 | -2.22% | -2.97%, -4.66% |
| Constructor | 952.08 / 938.75 | -1.40% | +0.27%, -1.97% |

One-argument calls vary from -0.14% to +3.60% and are not a stable independent
regression. Eight-local calls have a +1.17% first-cohort median but wider samples.
A separate private GC observer records zero timed-region GC events in all seven
cases for both variants (14 executions). Observer timings are not used as
unprobed performance results. Its CLI/source copies and input hashes are retained.
This excludes GC as the mechanism of these observed fixed-work loop differences.

Richards uses the unchanged bytecode runner, all 21 bytecode loads, its standard
single-suite selection and default timing. Five alternating rounds give:

| Variant | Richards median | Relative to reference |
| --- | ---: | ---: |
| Reference | 2476 | baseline |
| Final IR | 2439 | -1.49% |
| Private direct-entry experiment | 2446 | -1.21% |
| Private known-callee experiment | 2453 | -0.93% |

Final IR is lower than reference in every paired round. This supports a small
real loss in this workload, without establishing an exact population effect or
explaining every remaining full-suite metric. Crypto, PdfJS and RegExp have not
been individually attributed here. The prior -1.20% remaining-metrics aggregate
is a diagnostic exclusion, not an official score or a universally shared cost.

## Where the machine-code differences occur

`trace_paths.py` follows annotated branches through actual object disassembly.
The representative call0 has an ordinary function, nonexpired poll, no overflow,
no copied arguments/locals/captures, integer result, and no callee destructor.
The callee body, its return opcode and the enclosing loop are outside the count.
The paths include the invocation wrapper and dispatch instructions at each end.

| Representative phase | Reference instructions | Final instructions |
| --- | ---: | ---: |
| Frame entry and initial dispatch | 84 | 100 |
| Child cleanup and parent restoration | 22 | 31 |
| Result cleanup and next dispatch | 25 | 18 |
| Total | 131 | 149 |

These are executed-path instruction counts, **not hardware retired instructions
or cycle estimates**. Reference includes eight NOPs; final includes none. MOVs
can be cheap or eliminated by the CPU. Counts cannot be converted directly into
a slowdown percentage. The result cleanup has become shorter, while entry and
exit add work. The representative path has three more unconditional B instructions
(one to four); they are not extra per-bytecode C calls.

Concrete mechanisms visible in source and disassembly:

* Frame calculations, initialization, ownership and restoration are IR. Actual
  SP switching, fixed-register commits, BL/RET and C ABI marshaling remain small
  assembly boundaries. `frame_enter_call` and `frame_init_call` are separate LLVM
  functions across an opaque assembly terminal. LLVM cannot retain arbitrary
  live SSA facts across that terminal without an explicit interface.
* Frame entry loads the callee bytecode pointer, then initialization reloads it.
  Parent-frame information is also reloaded after publication, and the argument
  buffer is stored in the header then reloaded for register commit. The old
  assembly carried some of these values directly in temporary registers. The
  common raw i64 ABI lanes also lose narrow-value facts, producing operations
  such as re-zero-extending argc. These are interface/dataflow costs, rather
  than an inherent cost of expressing the logic in LLVM IR.
* LLVM bodies keep the interpreter register bank reserved. Restoration loads
  into temporary registers and uses seven MOVs to commit the bank; frame entry
  has a similar commit. The old assembly can directly load those registers.
  Snapshot MOVs add to the instruction count, but their cost is not established
  by counting alone. The previously rejected direct-register restore build is
  also measured in the first micro cohort and does not win consistently.
* Successful compact calls still use generic tag-based callee release. The
  machine sequence loads the tag, tests it, then loads the payload; reference
  used a paired load. A successful callee is known to be an object, but this fact
  was not expressed at this cleanup point. Some reference-count sequences also
  use SUB/store/CMP where old assembly used SUBS/store. Other generated release
  loops already use SUBS, so this is not a universal lowering failure.
* Initialization uses a vector literal load/store for an undefined value, where
  old short-frame code used an immediate plus paired store. Copy loops are
  unrolled, and the hot ordinary-function guard has a different branch layout.
  These change dependencies and code placement. Their isolated cycle effects
  are not measured here; larger initialization loops can also benefit.

## Counterfactuals and layout control

`direct_entry.py` preserves all entry ABI values while replacing the BL-to-stub
route with a direct BL. It removes one executed B and MOV per normal invocation.
In the first comparison, empty/one-argument calls improve about 1.17%/1.11%.

However, the edit shifts downstream code. `--layout-control` inserts an
unreachable NOP after each of the eight original resume branches. It preserves
executed routing while matching direct-entry downstream addresses. Five selected
linked opcode/native symbols have identical virtual addresses in the two builds
(`layout-addresses.json`). In that comparison direct entry is +0.26%/+0.16% slower
for call0/call1, while method3 improves 1.19%. Padding alone changes method3 by
+2.17% and missing-argument calls by +5.06% relative to current. Exact runtime
placement, scheduling and microarchitectural effects are not fully controlled.
We cannot assign the initial 1.1% gain solely to the removed instructions, or
identify instruction-cache versus branch-predictor effects without PMU evidence.

`known_callable.py` refines only the successful compact call0..3 function slot
to the object tag. Argument slots and destructor-resume handling remain generic;
the error-result branch precedes refinement. It removes a tag load/test, but not
the separate reference-count CMP. Empty-call CPU time improves 2.22% in its
cohort and Richards score improves 0.57% relative to final IR. Method3 becomes
2.25% slower despite its executed cleanup not receiving that specialization,
further demonstrating code-placement sensitivity. `--prefix` additionally
specializes the initial generic call/method prefix and often regresses; it is
not a recommended fix. Saved override files record both exact generator edits.

Both routing variants and both callee variants pass calls (210, no ordinary C
fallback), frame fallback (1792), differential codegen (16399/checksum
3225258874), constructors (40), and protocols (64). Generated callee variants
also pass the object audit: zero ordinary calls/returns, seven declared native
boundary return sites. These are smoke gates, not a full correctness claim.

## Implication

The strongest evidence locates a real small cost in JS call entry/exit, with
extra state reconstruction across IR/assembly boundaries and layout sensitivity.
It does not justify blaming all MOVs, GC, LLVM IR itself, or every remaining
Octane loss. No private prototype is promoted and no performance baseline moves.

The next production changes should explicitly carry immutable bytecode/parent
frame facts across the SP boundary where legal, preserve the argument-buffer SSA
value, express successful-callee facts, and reduce routing with layout controls.
Keep the fixed-register/SP ABI and C fallback semantics intact. This requires
generator/interface work, not an LLVM patch or GC-policy change. Check fixed work
and smoke correctness first, then a batch of unchanged non-PGO Octane tests.

## Reproduction

Run from the repository root with the recorded frozen artifacts present. Build
variants before timing, and run no concurrent compilation or benchmark workloads.
Use fresh output directories. `micro.py` checks binary hashes on every launch.

```sh
D=doc/asm/benchmarks/native-small-regressions-20261112
python3 "$D/micro.py" .obj-native-small/repeat-fixed --rounds 5 --iterations 20000000 \
  --variant before=.obj-reference-ir/verified/tos/qjs \
  --variant after=.obj-native-ir/abi-final/tos/qjs
python3 "$D/direct_entry.py" .obj-native-small/repeat-direct
python3 "$D/direct_entry.py" .obj-native-small/repeat-layout --layout-control
python3 "$D/known_callable.py" .obj-native-small/repeat-known
python3 "$D/known_callable.py" .obj-native-small/repeat-prefix --prefix
python3 "$D/trace_paths.py"
```

The observer script uses the existing `.obj-splay-diagnosis/final-build/quickjs.o`
and asserts its source matches the original plus the exact GC observer hooks;
its fixed output must be fresh. It does not change production C. Full hashes are
in `gc-observer-proof.json`. The original probe build is documented in
`../native-continuation-causes-20261112/`.

Richards is reproduced by `tools/bench-asm-codegen.py NEW_OUTPUT --rounds 5
--order alternate --suite Richards --bytecode-dir EXISTING_21_FILE_BYTECODE_DIR`
with `--cached NAME=RUNNER` for each recorded runner in metadata. All 21 hashes
are recorded and checked. Individual-suite scores do not replace full-suite
results. `assessment.json`, raw logs, metadata, smoke outputs and `paths.json`
retain both favorable and unfavorable experiments.
