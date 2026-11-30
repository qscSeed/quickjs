# Four guarded builtin calls on AArch64

Compared commit `425408b` with its parent `a607480` on the same machine. Both include the accepted Latin-1 regexp change. The separate uncommitted JS frame experiment was excluded. Both modes use C at O2 and generated LLVM IR at O3 with PGO and LTO disabled. The two archives in each mode have 33 members. Only the C core, the assembly bridge and the generated handlers differ. The raw timing metadata names the checkout parent because the run started before the feature commit. All collected candidate source hashes match the subsequently recorded feature commit.

## Complete Octane

Four serial rounds alternated forward and reverse order. Each of the 16 fresh processes loaded the same 21 offline bytecode files. The original version 9 total includes both latency components. Scores below are independent medians per binary. All timed samples are included.

| Mode | Baseline scores | Builtin scores | Baseline median | Builtin median | Score change | Paired total | Paired throughput only |
| --- | --- | --- | --- | --- | --- | --- | --- |
| plain | 8262 / 7346 / 7259 / 7234 | 8200 / 6928 / 7566 / 7284 | 7302.5 | 7425 | +1.68% | -0.44% | -0.30% |
| tos | 8123 / 8328 / 8031 / 8626 | 7903 / 8444 / 7945 / 8268 | 8225.5 | 8106.5 | -1.45% | -1.66% | -1.56% |

The throughput column is a diagnostic. Within each pair, geometrically average the ratios of the 15 throughput scores, then geometrically average the four paired ratios. The complete score uses the original Octane calculation.

## Fixed work

Each fresh process warmed up each loop for 32,768 iterations and timed 2,097,152 iterations with Date.now(). Four alternating process pairs per mode returned identical checksums. These measurements include the surrounding JS loop. The push loop grows arrays in groups of 1,024.

| Builtin | Plain median ms | Plain time saved | Cached median ms | Cached time saved |
| --- | --- | --- | --- | --- |
| charCodeAt | 36.5 → 23 | 36.99% | 35 → 23 | 34.29% |
| imul | 31 → 22 | 29.03% | 30 → 21 | 30.00% |
| sqrt | 34.5 → 25 | 27.54% | 31 → 23 | 25.81% |
| push | 33.5 → 24 | 28.36% | 31 → 22.5 | 27.42% |

## Call coverage

A separate cached run counted branches to each successful IR leaf and counted calls to the same four identified native functions at the generic direct-call bridge. Its instrumented score is excluded from all performance comparisons. Adaptive benchmark iteration counts can differ between runs.

| Builtin | IR hits | Direct C fallbacks | Hit rate |
| --- | --- | --- | --- |
| char_code_at | 16461957 | 3093546 | 84.18% |
| imul | 926132 | 88 | 99.99% |
| sqrt | 1471420 | 150 | 99.99% |
| push | 2109048 | 997741 | 67.89% |

## Same-executable fixed work

The cache-mode diagnostic uses one executable. A registration-time byte mask selects the four original C functions or the IR leaves. Six alternating pairs per workload use the same linked code, fixed iteration counts, bytecode and warmup. Each variant still pays the generic builtin-ID check. Time saved includes the hit path and its effect on the surrounding workload.

| Workload | C body ms per iteration | IR leaf ms per iteration | Time saved |
| --- | --- | --- | --- |
| richards | 1.547 | 1.552 | -0.33% |
| typescript | 820.347 | 816.244 | +0.50% |

## Generic calls and workload variability

The cache-mode probe and bypass controls differ in exactly six branch instructions in linked machine text. They place functions at the same addresses. The bypass branches enter the existing C bridge with the original argument registers. The probe branches enter the new IR classification. Six balanced pairs used Math.abs as an untagged native function, a small JS function as a control, and fixed-work Richards and TypeScript.

| Case | Bypass time | Probe time | Elapsed change |
| --- | --- | --- | --- |
| otherNative | 16.809 ns | 17.881 ns | +6.38% |
| jsCalls | 12.815 ns | 12.755 ns | -0.47% |
| richards | 1.606 ms | 1.561 ms | -2.84% |
| typescript | 783.323 ms | 802.356 ms | +2.43% |

Crypto and EarleyBoyer were selected after their full cached scores declined. Six orders of all three executables ran these original suites separately. A read-only binary audit overlapped part of the first isolated cohort. The table uses a fresh complete six-order repeat on the frozen executables. All samples from both cohorts are archived. The six-branch comparison isolates routing at fixed machine-code placement. The comparison to the original includes the complete build difference. These diagnostic samples use fresh runtimes and omit the other full-suite workloads.

| Case | Original | Six-branch bypass | IR enabled | IR vs bypass | IR vs original |
| --- | --- | --- | --- | --- | --- |
| Crypto | 3429 | 3419.5 | 3320.5 | -2.90% | -3.16% |
| EarleyBoyer | 5809 | 5940 | 6192 | +4.24% | +6.59% |

A separate four-pair Box2D run used the exact timed ordinary-mode binaries and loaded all 21 inputs while selecting only Box2D. Original scores were [9376.0, 9349.0, 9367.0, 6311.0] and candidate scores were [9153.0, 9172.0, 9252.0, 9457.0]. The median change was -1.56%.

## Validation

Disassembly of all six linked builtin regions in each storage mode shows zero call instructions. In the [cache-mode method entry](cached-call-method.disasm), integer multiply and hardware square root lower to `mul` and `fsqrt`. The success edge branches to the existing invocation-result continuation and the generic edge branches to the C bridge.

Both storage modes passed 181 builtin semantic checks and 242 final call-fixture checks including aliases, tail calls, interrupted push and observable conversions. The trace and inline-call configurations passed the code generator and ABI audit. The 16,399-case bytecode differential retained checksum 3225258874. Raw bytecode, ownership, interrupt, indexed, property, apply, frame, language and builtin suites passed. The generator passed 164 tests. Whole generated Mach-O and ELF objects passed the ABI audit with LLVM profile instrumentation enabled.

The [measurement data](measurements.json) include individual scores and timings, hashes, order, power information and machine-code audits. The fixed-work loops are in [micro.js](micro.js).
