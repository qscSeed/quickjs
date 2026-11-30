# Registration-time interpreter call entries on AArch64

Same-machine serial runs compare the frozen original C builtin bodies (a607480), the per-opcode ID probe (425408b), and registered entries (a6adc9c). All engines use the AArch64 bytecode interpreter, C at O2 and generated IR at O3. PGO and LTO are off.

## Full Octane

Two complete rounds ran in forward and reverse order. Each process loaded the same 21 bytecode files and completed all 17 components. The two percentage columns are geometric means of the within-round total-score ratios. The original Octane version 9 score includes both latency components.

| ABI | Original scores | ID probe scores | Registered scores | Registered vs ID probe | Registered vs original |
|---|---|---|---|---:|---:|
| plain | 7442 / 7574 | 7070 / 7554 | 7074 / 7716 | +1.10% | -1.59% |
| tos | 8027 / 7913 | 8031 / 7996 | 8437 / 8170 | +3.61% | +4.17% |

The cache-mode changes against the ID probe were +5.06% and +2.18%. The corresponding plain-mode changes were +0.06% and +2.14%. Across the 15 throughput components alone, geometric-mean changes against the probe were +3.07% cached and +1.41% plain.

Two rounds show the spread between paired runs and provide limited precision for small score changes. All subtests, binary and input hashes, and run order are in [measurements.json](measurements.json).

## Fixed-work controls

The plain ABI used six balanced orders of three executables. The cached ABI used eight balanced orders of four executables, including the earlier matching-address probe bypass. Each process ran the same warmup and work. Checksums agreed in every run. The native-call and JS-call controls timed 8,388,608 loop iterations each. The four builtin loops timed 2,097,152 iterations each. Times include surrounding JS work. [Call controls](untargeted.js) and [builtin loops](../ir-builtins-20261130/micro.js).

| ABI | Workload | Unit | Original | ID probe | Registered | Old probe bypass |
|---|---|---|---:|---:|---:|---:|
| plain | Math.abs | ns/iteration | 16.332 | 17.405 | 16.809 | — |
| plain | JS → JS | ns/iteration | 13.292 | 14.484 | 14.007 | — |
| plain | charCodeAt | ms | 38 | 23.5 | 25.5 | — |
| plain | imul | ms | 32.5 | 22.5 | 22 | — |
| plain | sqrt | ms | 36.5 | 26.5 | 26.5 | — |
| plain | push | ms | 34.5 | 25.5 | 26 | — |
| tos | Math.abs | ns/iteration | 16.570 | 17.107 | 16.451 | 16.510 |
| tos | JS → JS | ns/iteration | 12.934 | 12.934 | 13.292 | 12.875 |
| tos | charCodeAt | ms | 37 | 24 | 25 | 38 |
| tos | imul | ms | 32.5 | 22 | 22 | 33 |
| tos | sqrt | ms | 34 | 25.5 | 25 | 35 |
| tos | push | ms | 35 | 25 | 24 | 35 |

The old cached probe and its bypass have identical function addresses. The new executable has a different layout, so changes across versions include code placement and the surrounding call path.

## Code and validation

Each function receives an entry slot in existing object-header bits. The generic slot enters the C bridge with live arguments. The bytecode slot enters the existing JS frame path. The other four slots select shared IR bodies; only a semantic or runtime-guard failure reloads the call operands for the C bridge. Each call opcode supplies its own success and fallback continuations.

In both linked modes the builtin IR regions occupied 1,908 bytes in the ID-probe build and 692 bytes with registered entries. Those spans exclude the opcode bridges and dispatch table. The four new bodies have zero BL/BLR instructions.

Both storage modes passed 189 builtin semantic checks, 247 call checks, 421 ownership checks, 34 interrupt checks, and 25,136 raw-bytecode checks. The 16,399-case differential checksum was 3225258874. The generator passed 166 tests. The compact inline-call build passed the 247 call checks. The trace build and the profile-instrumented AArch64 ELF object passed ABI audits.
