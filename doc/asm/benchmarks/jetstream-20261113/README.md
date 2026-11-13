# JetStream 2.2 JavaScript comparison

The requested comparison uses the old x27-state adopted artifacts
(implementation a293258; frozen before its commit) and the current accepted
c692549 implementation. It does not compare against the original C interpreter,
handwritten assembly, or the rejected result-cache experiment. Both ordinary and
top-of-stack-cache modes use handlers O3, C O2, no PGO or LTO.

The official current JetStream repository is downloaded separately to
`/Users/wangyimin/workspace/meituan/jetstream` at
5fb9b4915f47792e6368d54d79ba3ba85e5600cc. This measurement uses the fixed
[JetStream 2.2 release](https://browserbench.org/JetStream2.2/) in
`/Users/wangyimin/workspace/meituan/jetstream2.2`; it does not use the development
branch. All 321 driver, workload and resource files are frozen (50,851,862 bytes)
in `.obj-jetstream/suite`. Download URLs, sizes and SHA-256 hashes are retained
in download-manifest.json. Slow release-site downloads were completed from
WebKit's official mirror; the release and mirror driver hashes are identical.

The host is Apple M5, 32 GiB RAM, macOS 27.2.1 (CST +0800); see host.json.
Measurements use the normal desktop session, without CPU affinity control.

## Protocol and limits

This is an **abbreviated JavaScript subset**, not an official complete JetStream
2.2 score. The release driver, workloads, workload validation, measurement and
scoring are unmodified. Only shell interfaces are supplied by
`tools/jetstream-shell.c`: source reads/evaluation, separate contexts in one
runtime, and promise-job draining. Realm functions retain their creation context;
the native temporary reference is released normally. No per-bytecode callbacks
or engine changes are introduced. Source compilation and any eval performed by
a workload remain part of the official driver behavior; this differs from the
previous offline-bytecode Octane protocol.

Each selected workload runs in its own fresh process, rather than carrying the
preceding workload's runtime/GC state. There are 8 iterations (including the
first), 3 processes per version/workload, and 4 versions. The driver owns First,
Worst and Average scoring; each workload's built-in validate() remains enabled.
First/Worst/Average retain their release definitions, but 8 iterations differs
from the release's per-workload counts (typically 120, WTB 5). The comparison
script saves per-iteration milliseconds before invoking the original scoring
method, outside the workload's measurement window.

All four equal-length executable paths contain verified copies of the adapters
linked against the exact frozen static libraries. For each workload, variant
order alternates forward/reverse across rounds. Workloads and variants execute
serially, with no concurrent compiler or correctness jobs during the comparison.
No successful timing samples are discarded. File and binary hashes are checked before and after
the batch. Per-case medians, CV, and geometric means are reported together with
individual process results; the aggregate covers only the common valid subset.

The release has 64 default tests. Five Wasm and two browser Worker tests are not
available in this QuickJS shell. Four additional LuaJSFight plans in the catalog
are not in the release's default selection and are not added to the comparison.
Of the remaining 57 JS workloads, three were excluded before timing:

| Workload | Reason |
| --- | --- |
| Basic | Requires RegExp.rightContext / RegExp.lastMatch; unavailable in this QuickJS build. Same failure observed in old cached, current plain/cached, and a C-only core diagnostic. |
| WSL | Its lexer also requires legacy RegExp.lastMatch/rightContext/leftContext. Current cached fails in the probe. |
| OfflineAssembler | Exceeds the predeclared 90-second compatibility-probe limit at 8 iterations, in both current cached and C-only diagnostics. This is a timeout, not proof of unsupported semantics or a new regression. |

No polyfill is installed for those legacy RegExp features. The upstream shell
error-reporting path also accesses document; the original error printed before
that secondary exception is preserved in compatibility/*.log. Babylon and zlib
initially required a missing read() shell alias; that alias was implemented and
those workloads passed the final compatibility probe. Early compatibility data
is not included in the performance comparison.

## Results

The old/current cohort completed all 648 processes successfully (5,184 raw
iteration samples). All source/binary hashes passed the final checks. The main
aggregate is the geometric mean of the 54 workload score medians (higher is
better), as declared by the comparison tool before timing.

| Mode | Old x27-state | Current c692549 | Change |
| --- | ---: | ---: | ---: |
| Plain | 50.376077 | 50.145774 | -0.46% |
| Cached | 53.152377 | 52.792706 | -0.68% |

The differences are small; these three abbreviated rounds do not establish a
stable regression. Cached paired synthetic-round aggregate changes are
+1.26%, -0.84%, -0.96%, so even their direction is mixed. Plain paired changes
are -0.98%, -0.04%, -0.54%. Per-case medians and complete raw samples are retained
without exclusions. [All 54 cases](before-current/cases.md); per-case CV and
per-round aggregates are in before-current/summary.json, with validation.json,
metadata.json and compressed runs/logs alongside.

The original-C cohort also completed: 486 fresh processes, all valid (3,888 raw
iteration samples). The exact current plain/cache binary hashes match the first
cohort. The original C core is e05db22, compiled O2. Support objects come from
the frozen library, with 75 source/header hashes checked against e05db22. ASM
is disabled, assembly archive members are removed, and assembly/profile symbols
are verified absent. See original-C/build-proof.json and
source-proof.json; no PGO or LTO is enabled.

| Mode | Same-cohort aggregate | vs original C |
| --- | ---: | ---: |
| Original C | 49.781784 | baseline |
| Current plain | 50.979501 | +2.41% |
| Current cached | 53.932872 | +8.34% |

Current cached is 5.79% above current plain in this cohort. Paired synthetic-round
changes versus C are +2.46%, +2.33%, +2.31% (plain), and +8.47%, +8.21%, +8.20%
(cached). Per-round aggregate CV is 0.030% for C, 0.067% plain and 0.123% cached.
These are configuration-specific subset results, not full standard-suite claims.
[All 54 C comparisons](original-C/cases.md); summary.json contains individual
CV and round aggregates, with metadata, validation and compressed runs/logs.

Largest cached gains versus C include navier-stokes +40.36%, gaussian-blur
+39.61%, float-mm.c +37.98%, n-body-SP +32.09%, and mandreel +31.03%. Some
workloads remain below C: hash-map -4.19%, date-format-xparb-SP -3.00%,
date-format-tofte-SP -1.88%, FlightPlanner -1.22%. These compare cached to C;
they do not measure the isolated effect of caching (for example plain is faster
than cached on navier-stokes).

The two tables are separate timing cohorts. Absolute current scores drifted
between them despite identical verified binaries; cause is not isolated. Use
only within-cohort ratios, not cross-table score division. The first cohort's
sub-1% differences and mixed cached round signs do not establish a stable
regression. The second cohort shows a consistent advantage over C in its three
rounds. No engine or workload code was changed for this experiment.

## Reproduction and evidence

* build-proof.json: exact four frozen libraries and runner hashes, modes/flags.
* before-engine-proof.json / current-engine-proof.json: original engine build,
  source, audit and correctness proof. Their accepted_parent is the Git HEAD at
  freeze time; the native-source hashes identify the pending code included.
* catalog.json / timing-plan.json: complete upstream catalog, selected 54 cases,
  and exclusions fixed before comparison.
* download-manifest.json: complete release resources and their original URLs.
* command.json: exact comparison command; substitute a new results directory
  when rerunning because existing evidence is never overwritten.
* compatibility/: preserved exception and timeout logs, outside final timings.

Build each shell by linking the same tools/jetstream-shell.c with its listed
libquickjs.a using clang -O2 -Wall -Wextra -Wno-unused-parameter -Werror,
-lm -lpthread -ldl. Running the shell from the frozen release directory with
WORKLOAD 8 selects one plan; --list prints the upstream catalog. --backend
verifies the interpreter mode. The diagnostic source_loads counter counts
load() evaluations (normally just the driver), not reads and loadString calls.

Both cohorts finished sequentially; 1,134 measured processes and 9,072 raw
iteration samples were retained. run-C-cohort.py is the reproduction driver for
the second stage; it waits for the first cohort to finish before compiling C.
To reconstruct its inputs, copy original-C/source-proof.json into
.obj-jetstream/C-original/source-proof.json, extract e05db22:quickjs.c there via
git show, and use the four frozen libraries/paths recorded above. The script
never overwrites an existing C-comparison directory. For a fresh independent
rerun, use tools/bench-jetstream.py with new output paths and the same 54 cases.
