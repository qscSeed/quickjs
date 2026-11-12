# Native/frame continuation IR evidence

Implementation: `86cdf5f`; preceding stages are listed in
[the design/validation record](../../NATIVE_CONTINUATION_IR.md). The ordinary and
TOS interpreters share typed operation/continuation descriptions. Remaining
assembly is the physical ABI/dispatch/CFI/C bridge.

## Correctness and identity

`compiler.log`: 124 compiler/native-object checks pass, including real Mach-O/ELF
objects and LLVM instrumentation. `smoke.log` and `extra-tests.json`: both modes
pass raw 14,292, differential 16,399, calls 210, ownership 265, interrupt/reentry
34, nonordinary fallback 1,792, comparisons 3,153, truthiness 122, indexed 149,
constructors 40 and the language/closure/loop/bigint/builtin checks. Ordinary JS
and base-constructor C fallbacks remain zero. Trace generation and root assembly
pass; the empty trace.log denotes successful commands.

`proof.json` freezes native source, object/runner hashes and the unchanged C
source inputs. `freeze-code-proof.json` confirms every frozen native input matches
86cdf5f and both modes use exactly the baseline's C library input. Boundary
manifests record native roles, ownership contracts, dispatch registers and exits.
The native ownership protocol is not a full arbitrary-memory linear proof.

Pre-existing plain for-await close-order and cached object-rest integration
failures remain outside this batch; passing smoke does not claim that entire
broader integration suite passes.

## Performance

All tests use existing 21 Octane bytecode files, one runtime per standard full
RunSuites, PGO off, handler O3, C O2 and LTO off. Binaries are frozen before timing;
no concurrent compilation or correctness workloads ran during timing.

| Full-suite median, two alternating rounds | Before | After | Change |
| --- | ---: | ---: | ---: |
| Ordinary | 7345.5 | 7601.0 | +3.48% |
| TOS cached | 8250.5 | 7876.5 | -4.53% |

These are the official scores, including SplayLatency. They are **not accepted as
a stable performance baseline**: the ordinary control itself fell from 7810 to
6881 (-11.90%). A post-batch process snapshot showed mediaanalysisd at 131.9% CPU
and a Chrome renderer at 51.4%. This snapshot establishes background activity at
inspection time, not the cause of every timing difference.

The full-suite cached RayTrace median changed 5206.5 -> 4507.5 (-13.43%), and Splay
throughput 10149.5 -> 8947.5 (-11.84%). In separate three-round diagnostics retaining
all bytecode loads/registrations and selecting just one suite:

| Cached isolated suite | Before | After | Change |
| --- | ---: | ---: | ---: |
| RayTrace | 4928 | 4894 | -0.69% |
| Splay throughput | 8964 | 9168 | +2.28% |

The large full-suite declines did not reproduce at that size. Shared-runtime
state and host load limit attribution; the isolated diagnostics do not replace
the official full-suite scores or prove that GC explains all differences. The
previously accepted Splay GC latency issue remains nonblocking. Production GC
thresholds, C algorithms and benchmark weights are unchanged. The prior stable
performance baseline is retained pending a quiet-machine full rerun.

## Intermediate experiments

- `frame-bench`: initial entry/cleanup batch, -2.43% ordinary/-2.88% cached.
- `frame-stages-deltablue`: source-stage isolation of the call-heavy regression.
- `snapshots-deltablue`: immutable SSA snapshots/arity specialization repair,
  +1.62% ordinary/+0.56% cached in the isolated three-round comparison.
- `final-bench`: first full root/poll continuation candidate, before exit repair.
- `inline-deltablue`, `inline-richards`: exit composition diagnostics.
- `direct-restore-experiment`: rejected direct fixed-register-load template; a
  large cached DeltaBlue decline was observed in its full-suite runs. Final code
  restores IR field loads and a canonical register commit.
- `final-full`: final implementation, official full-suite raw runs/logs/metadata.
- `raytrace-isolated-stages`, `splay-isolated`: final targeted diagnostics.

Every directory preserves raw samples and binary/bytecode hashes. No samples are
removed or replaced. Failed intermediate experiments are not performance gates.

## Reproduce

From the `quickjs-llvm-baselines` worktree, reusing the verified unchanged C
artifacts in the original handler worktree:

```sh
python3 -m unittest discover -s tools/asmgen -p 'test_*.py'
python3 doc/asm/benchmarks/layered-migration-20261111/build.py .obj-native-ir/reproduce --artifact-root ../quickjs-llvm-handlers
python3 doc/asm/benchmarks/native-continuation-ir-20261112/extra.py .obj-native-ir/reproduce
python3 tools/bench-asm-codegen.py .obj-native-ir/reproduce-bench \
  --bytecode-dir ../quickjs-ic-bench/arm64-bytecode-20261108/bytecode \
  --rounds 2 --order alternate \
  --plain before=.obj-reference-ir/verified/plain/runner \
  --plain after=.obj-native-ir/reproduce/plain/runner \
  --cached before_tos=.obj-reference-ir/verified/tos/runner \
  --cached after_tos=.obj-native-ir/reproduce/tos/runner
```

Output directories must not already exist. The builder verifies C/ABI source
identity against e05db22 and refuses stale-C reuse. For diagnostics, add
`--suite RayTrace` or `--suite Splay` and use fresh output directories.

Further contribution accounting and buffered GC/thread-CPU diagnostics are in
[the cached-score cause analysis](../native-continuation-causes-20261112/README.md).
That analysis preserves the original full scores and distinguishes observed GC
mechanisms from unproven attribution of the original run.
