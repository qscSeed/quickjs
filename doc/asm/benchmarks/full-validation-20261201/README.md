# Full Octane and test262 acceptance, 2026-12-01

The accepted source includes `47797eb`, which fixes a cached operand-stack bug exposed by full test262. No new test exclusions or expected failures were added. The ordinary property data path remains generated IR and does not acquire a C call.

## Versions and execution conditions

- Pristine upstream C: `7d1c13c5d8f8c6b32893786ed35cdcebd88194d2`, the fork point and local `origin/master`. A detached worktree builds the original engine and original C regexp/runtime. The local optimized `master` branch is not used as the open-source baseline.
- Before length/getter optimizations: `faa2a2ef3bd9da97812388392e8da7609d2bc216`, frozen `.obj-builtin-v2/{plain,tos}`.
- Initial current: implementation `3a5037e67961971fcdaa7e9abcba9db4ba246f15`, documentation HEAD `97025e7`, frozen `.obj-getter-v3/{plain,tos}`.
- Accepted current: `47797eb`, frozen `.obj-validation-fixed/{plain,tos}`.

Apple M5, macOS 27.2.1, Apple Clang 21; C O2 and LLVM handlers O3, PGO and LTO disabled. All benchmark processes are serial, with no compilation, profiling or test262 running concurrently. Hashes, power/thermal snapshots, commands and all raw logs are retained.

## Full Octane

Every process loads the same 21 original serialized bytecode files from `../quickjs-ic-bench/arm64-bytecode-20261108/bytecode`; it uses the original complete adaptive suite and original score formula, without a suite filter. Each process reports all 17 metrics and Score version 9 and passes the original benchmark correctness checks. The driver reports `bytecode_files_loaded=21 source_files_loaded=0`; dynamic eval performed by individual workloads remains enabled.

The initial cohort runs five versions in three rotating rounds (15 processes). Summary values are geometric means of the three original total scores, not sums or medians of component percentages. Throughput excludes the two latency metrics; all original metrics remain included in the official total.

| Initial version | Three total scores | Geometric mean |
|---|---|---:|
| Upstream C | 7380 / 7361 / 7225 | 7321.67 |
| Ordinary before | 8155 / 8273 / 8282 | 8236.46 |
| Ordinary current | 8316 / 8252 / 8227 | 8264.92 |
| Cached before | 8821 / 8928 / 8874 | 8874.23 |
| Cached current before correctness fix | 9024 / 9014 / 8879 | 8972.09 |

Ordinary current/before is **+0.35% total**, **+0.63% throughput**. Cached before the correctness fix is **+1.10% total**, **+1.22% throughput**. Initial Gameboy changes are +8.32% ordinary and +9.61% cached. The ordinary total gain is small relative to run variation and does not establish a significant broad speedup.

The initial ordinary current is +12.88% against pristine C; the initial cached current is +22.54%. These upstream ratios describe this initial cohort, not a separate post-fix pairing. Crypto's cached +7.55% component should not be assigned wholly to this optimization: the workload has random module initialization outside its RNG reset and adaptive encrypt/decrypt input differences. SplayLatency also varies; all raw samples are retained.

The correctness fix changes only cached selected-stack handling. The accepted ordinary executable has byte-identical `__text` to the initial ordinary executable; `quickjs.o` and ordinary generated handlers are byte-identical. Assembly object differences are debug metadata. Full section comparisons are in `fix-section-comparison.json`. Therefore the ordinary performance samples remain applicable. The cached image changes, so a separate three-round, alternating before/current full-suite cohort validates the accepted cached image. The final cached results are below; the ordinary row reuses the first cohort because its executable code and constant sections are byte-identical after the fix. Rows are paired within their own cohorts, and scores from the two cohorts are not pooled.

| Accepted comparison | Before geometric mean | Current geometric mean | Total change | Throughput change |
|---|---:|---:|---:|---:|
| Ordinary | 8236.46 | 8264.92 | +0.35% | +0.63% |
| Cached, post-fix cohort | 8821.29 | 8933.46 | +1.27% | +1.90% |

Final cached before scores are 8858 / 8671 / 8937; current scores are 8909 / 8875 / 9017. Each of the three paired total changes is positive: +0.58%, +2.35%, +0.90%. Throughput pairs are +1.57%, +3.07%, +1.06%. Gameboy improves +9.05%, with all three pairs positive. Both beginning and end record AC power, a charged battery, no thermal warning, and no CPU limit warning. All six runs complete the original correctness checks.

The gain is modest and not universal. In the final cached cohort PdfJS is +0.39%, Typescript -0.29%, CodeLoad +0.70%, and SplayLatency -6.83% (pairs -13.25%, -5.63%, -1.23%). The latency decline is retained as an unresolved component observation; this cohort does not establish its cause. The complete official score includes it. Crypto is +1.45% here, substantially below the initial cohort's +7.55%, illustrating why that initial component gain should not be treated as a stable isolated optimization. No extra timing runs or hand placement changes are used to select better scores.

## Full test262 differential

The corpus is exactly the upstream Makefile pin `7ab7fafa0003f73fc85c1b95d88094d33f7eb8bd`. The immutable GitHub tarball hash is recorded in `provenance.json`. Its 53,891 JavaScript files include fixtures; runner counts below are test files, not multiplied strict/nonstrict executions. Only the existing upstream `tests/test262.patch` is applied (Atomics timeout/harness utilities). All engines use the same upstream feature configuration, exclusions and skip rules.

One shared runner object is linked with each engine archive. The only harness instrumentation writes each worker's current test and appends failures under the existing mutex; the exact patch is `test262-runner-breadcrumbs.patch`. It does not change assertions, modes, feature detection or expected outcomes. Four runner threads execute strict/nonstrict variants as configured, including modules and asynchronous tests. Commands, configs and full outputs are retained under `test262/`.

| Version | Tested | Failures | Excluded | Skipped | Introduced failures |
|---|---:|---:|---:|---:|---:|
| Pristine upstream C | 52,644 | 19 | 47 | 903 | Baseline |
| Accepted ordinary | 52,644 | 19 | 47 | 903 | 0 |
| Accepted cached | 52,644 | 19 | 47 | 903 | 0 |

The three completed error files are **byte-identical**, including all 19 test paths, source lines and messages. Their shared SHA-256 is `89cff79d6ad1975ba8165b268dca17023be0221fcb54ae9b27b5716b70ef3f22`. Three failures concern imported resource-management modules and 16 are in staging/sm. They are reproduced on the pristine upstream engine and are not newly introduced by the fork. This is a differential acceptance result, not a claim of zero suite failures or full support for excluded/skipped features. The runner's `-u` writes every actual error and returns zero despite ordinary test failures; acceptance is based on completed summaries and exact failure-file comparison, not just exit codes.

## Cached correctness fix

The initial cached full run terminates with SIGSEGV in `find_own_property` / `JS_DefineProperty`, called from `JS_CopyDataProperties`. Worker breadcrumbs identify `language/expressions/class/dstr/gen-meth-static-obj-ptrn-rest-skip-non-enumerable.js`; the single test reproduces SIGSEGV with both the initial current and the pre-getter `faa2a2e` cached archive. The pristine C and ordinary engines pass it. A minimal standalone generator-rest example instead consistently produces TypeError on both old cached images.

`copy_data_properties` selects target, source and exclusion operands dynamically from bytecode bits. Its generated IR loads those stack cells before the general C-boundary materialization. When a selector names slot zero, the current owner is still in the cache registers while its reserved memory cell contains an older value. The C bridge receives the already-stale value; publishing the top just before C is too late. This is a pre-existing IR migration defect, not a new getter-call or GC-threshold change.

`47797eb` publishes the cached owner at entry before any dynamic selected load, and suppresses the redundant later service-boundary publication. The borrowing root identifies the affected entry. Ordinary code generation is unchanged; no C call or per-bytecode call is added. The cached generated text shrinks by four bytes. `tests/test_asm_object_rest.js`, integrated into `make test-asm`, adds 800 checks covering generator parameter/body rest, static/instance methods, ordinary rest, excluded/nonenumerable properties and spread. It fails on the old cached image and passes upstream, ordinary and fixed cached images. The original crash testcase also passes on both fixed images.

Both full fixed suites complete, with failure files exactly matching upstream. All 175 generator/ABI/object-audit tests pass. Each mode also passes 226 JS getter, 78 cached-property, 16,399 differential (checksum 3225258874), 1,156 builtin, 1,792 frame-fallback and 44 apply checks. Directed C checks per mode: 235 getter-frame/ownership, 61 prototype, 469 JS-call and 421 reference-count checks. `fix-validation.json` records final source and artifact hashes.

## Reproduction and retained evidence

The archived scripts preserve the actual ignored artifact locations and resolve the repository root using git. They are records of the existing frozen-artifact workflow, not a replacement standalone build system; `build-fixed.py` records the isolated-build commands and its existing support-object dependencies. Create the detached upstream worktree at the pinned commit, build with `make -j4 CC=clang CONFIG_LTO= libquickjs.a run-test262 qjs`, download the pinned corpus archive, then run `setup.py` once. `octane.py` and `octane-fixed.py` retain the original and final cohorts; `test262.py` and `test262-fixed.py` retain full-suite commands and crash markers. `compare-test262-final.py` compares completed failure records. `test262-all-results.json` also retains the failed initial cached attempt; its initial expected-errors file is deliberately omitted from the archive so it cannot be mistaken for completed results.

The pinned corpus and binary/archive objects remain in ignored local directories; the repository retains hashes, original outputs, configurations, scripts, the runner-only instrumentation patch and differential results. No corpus test is edited or excluded to obtain acceptance.
