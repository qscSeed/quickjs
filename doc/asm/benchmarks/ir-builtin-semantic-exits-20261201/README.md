# Keep builtin semantics in generated IR

Four direct-entry builtins previously restarted their complete C implementation for several ordinary inputs. This change accepts missing and extra arguments, handles non-string primitive numeric conversions in IR, reads selected rope characters without flattening, and appends all push arguments in IR. Array growth calls a dedicated allocation helper, then resumes IR; it does not restart generic push or create a native JS function frame. The feature is faa2a2e, compared with frozen direct-entry implementation f735dff.

## V8 reference and adaptation

The local V8 checkout is cb2460b3b87a93d51cdc81e55e1cc3945873f07e. MathImul and MathSqrt use ToNumber_Inline; GenerateStringAt performs index conversion before direct string access. StringCharCodeAt tries direct access and uses a runtime helper when required. BuildAppendJSArray reserves capacity before appending, and its CodeStubAssembler GrowElementsCapacity emits allocation/copy instructions for the fast case. These C++ generator helpers are not C++ runtime calls on every growth. V8 falls back when the fast allocation conditions do not hold.

QuickJS uses its existing realloc-backed storage rather than V8 allocation spaces. The new C helper performs the checked allocation only, including the existing capacity-growth policy and allocator/GC behavior. A typed IR continuation checks allocation status, appends argument owners, updates length, and returns through the saved invocation link. The helper does not repeat the receiver, class, writable-length or prototype checks, parameter padding, or native-function dispatch. Common single-argument push and flat-string integer-index accesses have dedicated hot entries, with shared descriptions for their generalized IR paths.

## Direct builtin exits in a complete untimed Octane run

| Builtin | Before complete C fallbacks | Before fraction | After complete C fallbacks | After fraction |
|---|---:|---:|---:|---:|
| char_code_at | 3342992 | 16.6431% | 2029 | 0.0101% |
| imul | 97 | 0.0105% | 88 | 0.0095% |
| sqrt | 197 | 0.0107% | 175 | 0.0095% |
| push | 1077595 | 32.2178% | 288 | 0.0086% |

The post-change run still made 970,542 allocation-helper calls. Those are real C crossings and are included in the post-change push denominator; they are not semantic fallback calls. The baseline had 950,714 capacity guard failures and 126,645 argument-count guard failures. A receiver-tag probe found 3,341,099 charCodeAt receiver misses, all tagged STRING_ROPE. Remaining post-change complete C exits were exclusively the interrupt-counter guard. These instrumented runs have adaptive work counts; compare normalized fractions rather than treating raw totals as equal work. The scope is direct threaded builtin entries, not every C API, bound/proxy or apply route. Instrumented scores are excluded from performance results.

## Fixed-work timing

Eight balanced process pairs per ABI execute the same 16 workloads and fixed iteration counts, with matching checksums in all 512 timing samples. C is O2 and handlers O3, with PGO and LTO disabled. Equal-length frozen executable paths are used within each ABI. No compiler, profiler or diagnostic run overlaps these measurements. All samples are retained. Negative changes below mean less elapsed time.

| Workload | Ordinary elapsed change | Cached elapsed change |
|---|---:|---:|
| chars | +1.40% | +1.55% |
| ints | -0.74% | -4.20% |
| roots | +0.22% | -1.01% |
| pushes | +0.18% | +1.29% |
| otherNative | -0.86% | -0.79% |
| jsCalls | -0.51% | -3.67% |
| slowSqrt | +0.49% | -0.41% |
| slowImul | -14.37% | -14.35% |
| slowChars | -23.97% | -18.66% |
| slowPush | -13.60% | -10.65% |
| ropeChars | -22.35% | -23.45% |
| deepRopeChars | -22.65% | -22.59% |
| freshRopeChars | -83.62% | -83.44% |
| tinyPush | -4.41% | -5.46% |
| missingChars | -23.72% | -24.63% |
| extraSqrt | -10.70% | -12.62% |

These are whole-loop timings, including surrounding JS operations, allocations and GC; they are not pure single-instruction or single-helper costs. Workloads within each process share a runtime. Fresh-rope access avoids a full flattening allocation and copy, which explains its much larger local benefit. No new uninstrumented full Octane score is claimed for this change.

The generalized implementation initially increased cached pushes time by 3.63%. Specializing the one-argument path restored the 32-bit increment/capacity check and removed the generalized append branch on that hot path. A separate flat-string hot entry similarly avoids sending the common case through rope/conversion control flow. Both descriptions remain shared across the two interpreter ABIs.

Final fast-path changes remain small and noisy. Ordinary chars is +1.40% and cached chars +1.55%; pushes is +0.18% and +1.29%. Exploratory unadjusted 95% paired log-t intervals for these four measurements all include zero (cached chars -3.36% to +6.70%; cached pushes -1.57% to +4.23%). These data do not establish an exact match or a stable regression. Generic JS-call control changes also include placement effects and have intervals crossing zero; they are not attributed to builtin semantic work.

## Correctness and ABI

Both ABIs passed 1,156 builtin semantic checks, 469 call checks, 25,136 raw-bytecode checks, 421 ownership checks, and 34 interrupt checks. The existing 16,399-case bytecode differential retains checksum 3225258874. All 170 generator tests passed, including profile-instrumented Mach-O/ELF and inline-call configurations. C-interpreter and CONFIG_CHECK_JSVALUE syntax checks passed.

New tests verify actual rope tags, Latin-1/UTF-16 and surrogate boundaries, defaults and ignored extra arguments, ToUint32 across subnormals/NaN/infinity and wide exponents, repeated object arguments and self-references, read-only/prototype fallback semantics, interrupt propagation, and an allocation failure that neither mutates length nor acquires argument owners. The failure fixture forces a backing-store realloc above the small-block arena cutoff. Forced-GC growth keeps operands rooted. Saved argument spans and result links are checked by the typed verifier.

A full C+handler LTO cached build at the feature commit passed the final-object ABI audit, CFI validation and nine JS suites. All 935 generated entries remain present, and the final IR code contains zero normal calls. The main non-LTO binaries likewise pass their complete handler ABI audits; allocation calls remain in the explicit assembly boundary.

The [measurement archive](measurements.json) contains every timing sample, intermediate diagnostic cohorts, normalized exit counts, source/binary hashes, object audits, V8 reference hashes, and the LTO smoke proof. [micro.js](micro.js), [measure.py](measure.py) and [profile.py](profile.py) retain the experiment. Raw correctness and counter-run outputs are in [logs](logs).
