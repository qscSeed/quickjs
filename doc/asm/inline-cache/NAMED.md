# Executable named-property IC stage

Historical checkpoint: the PC directory described below is superseded by [explicit feedback operands](FEEDBACK-VECTOR.md).

This is an implementation checkpoint, **not final performance acceptance**. The frozen accepted baseline remains `68a1166`. Prototype/getter/missing-result handlers, a shared megamorphic cache, keyed integration and final full-suite acceptance remain required by `PLAN.md`.

## Executed paths

Generated `get_field`, `get_field2` and `get_length` now probe per-bytecode-site feedback before lookup. `put_field` probes the same feedback layout and reuses the existing publish-before-release heap replacement/completion. Both stack ABIs share the same typed builder. Common monomorphic and primary polymorphic hits compare a nonzero layout identity and a canonical class/kind tag, read the current object property storage and use the cached property index. Secondary polymorphic entries use a bounded generated IR loop. No property value or receiver is stored in a cache entry. Cold load recording resumes the existing shared IR lookup; unsupported, disabled and currently megamorphic cases use that lookup without adding repeated recording calls. Stores record at their existing cold semantic C boundary.

Feedback preparation allocates a direct end-PC directory together with the vector. Directory entries are 32-bit byte offsets of slots, avoiding per-hit slot-size multiplication or an index-width branch. Its unsigned address bias is `uintptr_t(pc_map) - uintptr_t(bytecode_start) * 4`; the emitted ordinary IR load address is `bias + end_pc * 4`. Arithmetic wraps in the unsigned address width and the final address is inside the allocated directory. No out-of-object C pointer is formed. Directed checks verify this address equation against actual compiler output. Existing bytecode bytes, jump/source offsets, serialization and ROM ownership remain unchanged.

The directory covers opcode end positions, not operand bytes. A zero directory entry falls back safely. Optional preparation failure installs a shared empty descriptor, so allocation failures do not turn into a new C call on every subsequent property access and do not change an existing pending exception. The shared descriptor is neither freed nor charged as a private allocation.

`JSICHandler.fast_guard` occupies the previous four padding bytes: `class_id | kind << 16`. Every publish/update canonicalizes it. Loads compare the receiver class directly against that tag for kind zero; stores add the store-kind bit. This combines the successful class and kind guards while retaining cold discrimination between another receiver class and an unsupported descriptor. The first polymorphic entry has a borrowed inline mirror; only its array entry owns the retained atom key.

The main load IC entry and shared generic lookup are separate typed IR regions. Primitive string length remains a direct load in the main entry. Receiver-preserving method lookup keeps the original stack behavior and existing JS/native call ABI. Ordinary memory accesses remain LLVM loads/stores. The only new register snapshot is the explicit PC snapshot needed to index feedback after operand decoding; it contains no memory access.

## Verification

- 178 generator/ABI/object-audit checks pass, including rejection of missing/forged layout, class/kind guards and a PC snapshot moved before operand decoding.
- Each native mode passes 129 feedback checks, 906 layout checks and 242 named-IC checks. The named checks assert exact recording counts, exercise matching shapes with different classes, descriptor invalidation, compaction and changed property indices, strict/sloppy stores, get_length, receiver-preserving method calls, current-value reloads, reference counts, forced GC and allocation failure.
- Temporary hash-bucket ablation after warmup proves primary and secondary loads and stores bypass hash lookup. The bucket is restored before further JS work. This is deliberate white-box evidence, not just a semantic test that could pass through fallback.
- The packed-guard/bias revision also passes both native directed tests with an ASan-instrumented engine (242 checks per mode); support archives and generated assembly are not sanitizer-instrumented. The subsequent cold-region split has separate native correctness checks; this does not claim a fully instrumented whole test262 suite.
- Both final native builds complete test262: 19/52,644 errors, 47 excluded, 903 skipped, with error files byte-identical to pristine upstream. Existing getter, ownership, prototype, rest, differential, builtin, frame and apply checks also pass. The C `make test-ic` path passes feedback/layout checks; native hit checks explicitly skip in C mode.

Source/artifact hashes, actual object audits, directed/build output, disassembly and full test262 results are in `evidence/named/`. LLVM objects contain zero normal calls. Fixed C bridges occur only at cold recording or existing semantic/destructor boundaries.

## Performance diagnostics and unresolved costs

The first diagnostic showed extra receiver tag/payload reloads in ordinary mode after the PC snapshot's memory clobber. VM owners are immutable in this no-C region, so the lowering now snapshots them once, as heap stores already did. This removes the redundant release-time reclassification. A precomputed PC directory address and packed class/kind guard reduce additional metadata work. None of these changes reserve another register or introduce hand padding/order files.

A separate final fixed-work diagnostic runs 16,777,216 iterations per case, three rotating serial rounds per ABI, with unmeasured per-image warmups. It compares the current IC against the frozen layout-safety stage `edb2347`, **not the original accepted baseline**. Compilation, profiling and test suites do not overlap timing. The raw first and intermediate diagnostics are retained separately and are not pooled.

| Workload | Ordinary elapsed change | Cached elapsed change |
|---|---:|---:|
| Own data load | +2.20% | -7.65% |
| Prototype load through current fallback | +14.99% | +1.16% |
| Store plus load | +6.54% | -1.18% |
| Array.length | +2.77% | -4.43% |
| TypedArray.length through current fallback | +14.00% | +11.46% |

The cached aggregate contains an abnormally slow first baseline process. Its later paired changes show own loads -2.54%/-1.26%, stores +3.81%/+3.50%, prototype loads +6.04%/+5.74%, and TypedArray.length +19.56%/+16.52%. Therefore the larger aggregate cached wins are **not accepted optimization claims**. An earlier ordinary-baseline outlier had 2,133 involuntary context switches versus 85/106 in later identical-image runs and nearly identical instruction counts; it is retained rather than used to claim a speedup.

The trustworthy conclusion is that executable caching works, but metadata addressing and fallback costs are not yet acceptable as the final port. Prototype reads currently perform IC checks and then the old lookup; they need actual guarded prototype handlers. Store controls also retain real overhead. The accepted baseline is not advanced. A useful next optimization is a per-frame feedback pointer, analogous to V8's feedback frame slot, to remove the extra bytecode-pointer hop without adding a reserved register; its call-entry cost must be measured, not assumed free. Prototype dependency/validity and shared megamorphic handlers remain mandatory, followed by keyed paths and full original Octane acceptance against `68a1166`. No PGO/LTO or manual code-address tuning is used to hide these costs.

## Full-suite follow-up

The fresh integrated comparison against `68a1166` finds ordinary total -2.27% and cached total -3.78% across three non-PGO/non-LTO rounds. Throughput components also regress, so latency noise does not explain the whole result. Upstream, both baseline modes and both named-IC modes have exactly the same 19 test262 failures out of 52,644 tests. See [the full report](ACCEPTANCE-20261201.md) and `evidence/full-suite/`. Performance acceptance fails; the baseline remains unchanged.
