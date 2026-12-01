# Isolated Octane follow-up and Crypto input diagnosis

Compare frozen direct-entry f735dff with semantic builtin faa2a2e. C O2, generated handlers O3; PGO/LTO disabled. No engine code or binary changed during this diagnosis. Every timing process runs serially. The executable and input hashes are retained in measurements.json.

## Three isolated suites

Each fresh process uses the existing `candidate --run BYTECODE_DIR --suite NAME` filter. All original 21 bytecode files still load, while only the selected suite executes. This removes preceding benchmark execution, not module initialization, allocation, or GC within the selected suite. Original warmup, adaptive iteration counts, and correctness checks remain enabled. There are three rounds per ABI and implementation (36 runs); suite order rotates, and implementation/ABI order reverses in round 2. All 36 runs passed; all samples are retained.

Score changes are geometric means of paired current/before ratios; higher is better. These diagnostics do not measure GC frequency or pause duration. A difference between the historical full-suite cohort and this later isolated cohort cannot by itself establish GC causality.

| Suite | ABI | Before scores | Current scores | Isolated change | Prior complete-suite change |
|---|---|---|---|---:|---:|
| PdfJS | plain | 7168 / 13449 / 13513 | 13310 / 13410 / 13461 | +22.64% | -0.54% |
| PdfJS | tos | 13965 / 13924 / 13856 | 13883 / 13843 / 13722 | -0.71% | -0.43% |
| Typescript | plain | 33300 / 28621 / 32888 | 33033 / 32871 / 32913 | +4.47% | -0.58% |
| Typescript | tos | 36275 / 36368 / 36059 | 36069 / 36213 / 36347 | -0.07% | +0.35% |
| CodeLoad | plain | 43771 / 43379 / 43703 | 43704 / 43028 / 43382 | -0.57% | -2.70% |
| CodeLoad | tos | 44133 / 43916 / 43618 | 43630 / 43249 / 43466 | -1.00% | -1.97% |

The ordinary baseline has conspicuous low samples: PdfJS 7168 versus its other 13449/13513 scores, and Typescript 28621 versus 33300/32888. They remain included in the geometric means above. Accordingly, the apparent ordinary PdfJS +22.64% and Typescript +4.47% are not established optimization gains. The median paired changes are PdfJS -0.29%, Typescript +0.08%, CodeLoad -0.73%. These are supplementary descriptive statistics, not replacement official scores. The cause of the low samples was not captured.

Cached PdfJS declines in all three pairs (-0.59%, -0.58%, -0.97%); cached CodeLoad also declines in all three (-1.14%, -1.52%, -0.35%). Ordinary CodeLoad declines in all three (-0.15%, -0.81%, -0.73%). These are candidates for small implementation/placement effects that persist without preceding suites. Three pairs are insufficient to establish their precise size or mechanism. Cached Typescript changes direction and averages -0.07%, effectively flat in this cohort.

## Crypto workload and confounds

The workload selects `am3` with 28-bit digits (crypto.js:1677). Its big-integer inner loop (108–121) uses ordinary multiplication, integer shifts and indexed array reads/writes. It does not call Math.imul, Math.sqrt or Array.push in that loop. charCodeAt is used outside the arithmetic loop for text and key parsing.

A confirmed input confound exists in the unmodified suite. `crypto.js:1415–1425` initializes a 256-byte random pool when the module loads. `base.js:341` resets Math.random only when running the suite, after the pool has already been initialized. All 12 native-seed diagnostic processes had different pool hashes. Moving ResetRNG before loading crypto.js makes pool hashes identical. This is a diagnostic harness change, not a production engine or official benchmark change.

Fixing the initial pool alone is insufficient: Encrypt is time-adaptive, and its final ciphertext becomes Decrypt input (`crypto.js:1683–1695`). Different Encrypt iteration counts therefore select different Decrypt inputs. This demonstrates uncontrolled work/input, not that it explains all of the original -1.46% cached score change.

In six cached pairs, native-pool isolated score change was -0.82%; pool-only-fixed score change was +0.52%. These remain adaptive and are not equal-work proof.

## Fixed original-bytecode Crypto

A second diagnostic preserves the exact frozen Octane executable images and original crypto.js.qbc. Only run.js.qbc changes: reset the pool before crypto module loading, force deterministic work, run Encrypt 512 and Decrypt 32 times for both warmup and measurement, and print phase times and final ciphertext afterward. All 12 processes (six balanced pairs, cached ABI) have identical pool and final-cipher hashes, and all decrypt checks passed. These phase results are diagnostic and are not official Octane scores.

| Phase | Elapsed change | Exploratory paired log-t 95% interval |
|---|---:|---|
| Encrypt | -0.79% | [-3.27%, +1.75%] |
| Decrypt | -0.41% | [-2.25%, +1.47%] |

## Separate fixed-work hardware counters

The frozen qjs CLI images run original Crypto source compiled before timing. This is an additional diagnostic: CLI code placement differs from the Octane runner. Both implementations use identical seeded pools, warmup counts, ciphertext and fixed work (Encrypt 128 or Decrypt 16). Twelve balanced pairs per ABI use process stop/resume snapshots of proc_pid_rusage instructions/cycles around only the measured loop. The 96 samples retain exact cipher hashes. CPU time is stored in Mach absolute ticks, not nanoseconds.

| ABI | Phase | Wall time | Retired instructions | CPU cycles | Wall 95% interval |
|---|---|---:|---:|---:|---|
| plain | Encrypt | -0.37% | -0.0092% | -0.39% | [-0.92%, +0.18%] |
| plain | Decrypt | -0.88% | -0.0060% | -0.91% | [-1.82%, +0.08%] |
| tos | Encrypt | -0.31% | -0.0056% | -0.46% | [-1.29%, +0.68%] |
| tos | Decrypt | +0.63% | +0.0089% | +0.70% | [-1.04%, +2.33%] |

All CLI wall/cycle intervals include zero. Retired instruction changes are about 0.01% or less. These data do not reproduce a stable 1.46% fixed-work regression or show a substantial increase in work. Intervals are exploratory, unadjusted paired log-t intervals, not guarantees against code-placement or allocator effects.

## Static code and builtin observations

In the cached objects, 924/932 common generated functions have identical instruction hashes after masking relocation immediates and trailing alignment. Eight changed functions are call0/call3 entry pairs and the four builtin entries. Arithmetic, shift, indexed array and call1/call2 bodies match by this test. Of 2016 common C functions, 2004 match, including JS_RunGC; the changed functions are cold/outlined functions. Relocation target identity and dynamic call frequency are not proven by these hashes, so this is not a proof of identical execution.

Untimed Crypto-only builtin probes show charCodeAt on its flat-string success path, no imul/sqrt entries, and no significant semantic fallback workload. The old probe reports 1,804,416 char successes and 166 C exits; the new probe 1,889,518 successes and 190 C exits (interrupt guard). Small push traffic belongs to setup/reporting, including 21 allocation events. Probe workloads are adaptive, and scores are excluded from performance analysis. Raw labeled counter logs are archived.

## Findings and limits

The original cached Crypto -1.46% cannot presently be called a stable interpreter regression. Its input was not held constant, and equal-work instruction/cycle measurements do not show a substantial execution expansion. GC/runtime history and code placement remain possible contributors, but neither has been isolated as the cause. The other three suites do not all behave alike: small PdfJS and CodeLoad declines persist in isolation; cached Typescript is flat. Therefore a blanket attribution of every decline to shared-runtime GC is unsupported.

No production optimization, GC policy change, padding, or code-layout workaround is applied. Reproduction scripts record the experiment and refer to the original ignored artifact directories. Full timing rows, binary/input hashes, code comparisons and raw logs are in [measurements.json](measurements.json) and [logs](logs).
