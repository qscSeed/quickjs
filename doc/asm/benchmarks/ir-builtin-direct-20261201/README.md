# Direct IR builtin entries and static slow targets

The baseline is the dedicated-class, index-table dispatch implementation at 1b60508. The candidate is f735dff. Both use C at O2 and LLVM handlers at O3, with PGO and LTO disabled. Four rounds rotate the first executable, and all processes run serially. Every one of the 16 complete Octane processes loaded the same 21 offline bytecode files and passed the suite. All timing samples are retained.

## Full non-PGO Octane

| ABI | Baseline scores | Direct-entry scores | Baseline geometric mean | Direct geometric mean | Total change | Throughput change |
|---|---|---|---:|---:|---:|---:|
| plain | 8133 / 8190 / 8235 / 8279 | 8235 / 8308 / 8211 / 8259 | 8209.1 | 8253.2 | +0.54% | +0.94% |
| tos | 8925 / 8830 / 8911 / 8906 | 8916 / 8905 / 8641 / 8930 | 8892.9 | 8847.2 | -0.51% | -0.42% |

Total changes geometrically average the new/old total-score ratio in each round. The original Octane version 9 score includes latency components. Throughput changes average the within-round ratios of the 15 throughput scores.

## Fixed-work microbenchmarks

Twelve process pairs per ABI alternate variant and ABI order. Each fresh process warms each loop with 32,768 iterations. Fast builtin loops time 2,097,152 iterations, generic call controls time 8,388,608, and slow builtin loops time 1,048,576. Every checksum agrees. Times use performance.now() and include surrounding JS work.

| ABI | Case | Baseline median ms | Direct median ms | Paired elapsed change |
|---|---|---:|---:|---:|
| plain | chars | 23.254 | 23.123 | -0.91% |
| plain | ints | 21.750 | 21.843 | -0.10% |
| plain | roots | 25.873 | 25.798 | -0.25% |
| plain | pushes | 24.133 | 23.853 | -1.02% |
| plain | otherNative | 136.780 | 137.248 | +1.71% |
| plain | jsCalls | 112.956 | 114.267 | +1.32% |
| plain | slowSqrt | 44.187 | 41.925 | -5.07% |
| plain | slowImul | 18.878 | 16.109 | -14.38% |
| plain | slowChars | 19.265 | 16.581 | -12.91% |
| plain | slowPush | 23.102 | 20.597 | -10.75% |
| tos | chars | 21.243 | 22.328 | +5.34% |
| tos | ints | 20.089 | 19.964 | +1.25% |
| tos | roots | 23.308 | 22.814 | -2.20% |
| tos | pushes | 22.086 | 22.077 | +0.98% |
| tos | otherNative | 124.166 | 125.114 | +2.48% |
| tos | jsCalls | 96.218 | 99.991 | +5.36% |
| tos | slowSqrt | 44.302 | 41.793 | -5.84% |
| tos | slowImul | 17.357 | 14.571 | -13.43% |
| tos | slowChars | 18.142 | 15.946 | -12.12% |
| tos | slowPush | 22.069 | 20.155 | -7.99% |

The four slow cases exercise numeric strings in sqrt, fractional arguments in imul and charCodeAt, and two-argument push. The scripts are in [micro.js](micro.js).

## Call representation

JS_CLASS_IR_BUILTIN reuses the native function-pointer slot at object offset 48 for the threaded LLVM entry. The object size is unchanged. Interpreter call sites load that pointer into x8 and jump to the shared invocation boundary, which saves the original argument span, supplies the opcode result continuation and branches through x8. Every IR leaf branches directly to its linked qjs_ir_NAME_slow entry on failure. That entry invokes the corresponding fixed C implementation and returns to the same opcode result continuation.

The C frame, realm selection, argument padding and signature implementation share a single source algorithm. The per-builtin wrappers supply a fixed original C target, signature and arity, so their generated slow bodies bypass JS_CallInternal, class-call selection and generic native-signature dispatch. Original operands and the result continuation are preserved for this boundary by the native IR verifier. Polling occurs once before semantic conversion or mutation.

A one-byte descriptor ID remains in existing padding for C-ABI callers and JS_IsCFunction identity checks. These cold compatibility paths can recover the original native target. The interpreter fast and static slow paths load neither this ID nor a dispatch-table entry.

## Verification

Both ABIs passed 189 builtin checks, 256 invocation checks, 421 ownership checks, 34 interrupt checks and 25,136 raw-bytecode checks. The 16,399-case differential checksum was 3225258874. All 168 generator tests passed. The compact inline-call build passed 256 invocation checks. Trace and profile-instrumented AArch64 ELF generation passed ABI audits. Both C-interpreter and CONFIG_CHECK_JSVALUE syntax checks passed.

Linked disassembly verified direct object-slot loads, direct per-builtin slow branches, zero BL/BLR in the IR leaves, and no JS_CallInternal or js_call_ir_builtin redispatch in the specialized slow bodies. Linked disassembly, binary/source/input hashes, order, power/thermal reports, raw component scores and every micro sample are in [measurements.json](measurements.json).


The full-suite changes in this cohort are +0.54% ordinary and -0.51% cached. The four specialized slow-case loops reduced elapsed time by 5.07% to 14.38% ordinary, and 5.84% to 13.43% cached. Cached charCodeAt and JS-to-JS loops increased elapsed time by 5.34% and 5.36%. The cached complete-score difference is influenced by its third pair (-3.03%); all four pairs remain included. These measurements show a benefit in semantic fallback work and mixed results in the complete suite. The executables have different code layouts, so loop changes also include placement effects.
