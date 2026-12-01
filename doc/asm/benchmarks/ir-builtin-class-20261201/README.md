# Class-based IR builtin dispatch

The existing registered-entry interpreter at 69237ec is compared with dedicated IR builtin classes at 1b60508. Both frozen builds use C at O2 and handlers at O3. PGO and LTO are off. Each complete suite loads the same 21 bytecode files. Both binaries are assembly interpreters.

## Full Octane

Four complete rounds alternate forward and reverse order. Changes use the geometric mean of each new/old score ratio paired within a round. The original version 9 total includes latency components.

| ABI | Old scores | New scores | Paired total change | Throughput change |
|---|---|---|---:|---:|
| plain | 7948 / 7870 / 6875 / 7763 | 7817 / 7708 / 7550 / 6532 | -2.87% | -2.75% |
| tos | 8588 / 8669 / 8345 / 7757 | 8714 / 8519 / 6472 / 6864 | -9.05% | -8.31% |

The ordinary-mode paired changes were -1.65%, -2.06%, +9.82% and -15.86%. Cached changes were +1.47%, -1.73%, -22.44% and -11.51%. Every sample is included. During the third cached pair a process snapshot showed substantial activity from system and UI processes. Thermal reports at the start and end contained no warning. The contribution of scheduling and code changes to these large differences is unresolved. These complete-suite results establish no performance gain for this experiment.

## Fixed-work microbenchmarks

Twelve serial process pairs per mode alternate order. Each fresh process runs the six loops in [micro.js](micro.js), using performance.now(). Four builtin loops execute 2,097,152 iterations each and both call controls execute 8,388,608 iterations each. Every checksum agreed. Times include the surrounding JS loop. All timed samples are retained.

| ABI | Case | Unit | Old median | New median | Paired elapsed change |
|---|---|---|---:|---:|---:|
| plain | charCodeAt | ms | 22.956 | 23.277 | +2.92% |
| plain | imul | ms | 21.712 | 21.762 | +1.36% |
| plain | sqrt | ms | 25.484 | 25.643 | +1.08% |
| plain | push | ms | 24.712 | 24.618 | -1.68% |
| plain | Math.abs | ns/iteration | 16.421 | 16.348 | +0.07% |
| plain | JS to JS | ns/iteration | 13.764 | 13.549 | -1.49% |
| tos | charCodeAt | ms | 21.883 | 21.481 | -2.37% |
| tos | imul | ms | 20.403 | 20.062 | -1.40% |
| tos | sqrt | ms | 23.199 | 22.987 | +3.49% |
| tos | push | ms | 22.986 | 22.609 | -0.36% |
| tos | Math.abs | ns/iteration | 14.909 | 15.020 | +1.31% |
| tos | JS to JS | ns/iteration | 11.608 | 11.529 | -0.33% |

The executables have different code layouts. These measurements include object construction, function routing and code-placement effects. Small changes require interpreting the individual paired samples.

## Implementation and verification

Only the four registered native implementations receive JS_CLASS_IR_BUILTIN. The IR index occupies existing cfunc union padding at offset 60. Object allocation and free paths no longer write a general call-entry bitfield. The interpreter checks object tags and reads class_id once. JS bytecode functions branch to the existing frame entry. IR builtin functions load their index and select their shared body. Other values enter the semantic C bridge. Semantic guard failures within IR leaves retain the C implementation for conversions, errors and uncommon receiver cases.

Linked disassembly of ordinary and cached call, call_method, call1 and call2 entries passed checks for one class load, the JS comparison ahead of the IR comparison, and an IR-only index load. The entries contain no LSR/UBFX, BL or BLR instructions.

Local branch weights favor object values (99:1) and JS bytecode calls (9:1). A zero-instruction llvm.sideeffect marker on the secondary class check keeps LLVM from merging the checks into a switch and placing the IR class before the JS class. These annotations are restricted to call dispatch.

The appended IR class reuses native-call, finalization and realm tracing. Public JS_IsCFunction and function-realm queries recognize it. Both modes passed 189 builtin checks, 253 call checks, 421 ownership checks, 34 interrupt checks and 25,136 raw-bytecode checks. The 16,399-case differential checksum was 3225258874. The generator passed 167 tests. The inline-call build passed 253 call checks. Trace and profile-instrumented ELF builds passed ABI audits. A C-interpreter syntax check passed.

The [measurement data](measurements.json) retain every sample, full-suite component scores, execution order, source hashes, binary hashes and input hashes.
