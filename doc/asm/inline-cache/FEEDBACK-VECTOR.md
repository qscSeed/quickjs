# Explicit feedback operands and a function-shared vector

Historical checkpoint: the current compiler-owned slot layout and version-7
format are documented in [COMPILE-METADATA.md](COMPILE-METADATA.md).

Parent: `5fa2996`. This implements the user's 2026-12-02 instruction permitting bytecode layout changes. The accepted performance baseline remains `68a1166`; keyed execution, applicable store transitions and whole-suite acceptance are still pending.

## Reference and representation

The local V8 reference is commit `cb2460b3b87a93d51cdc81e55e1cc3945873f07e`. `src/interpreter/bytecode-array-builder.cc:943` emits `GetNamedProperty(object, name_index, feedback_slot)` and `GetKeyedProperty(object, feedback_slot)`. Their `kFeedbackSlot` operand is declared in `src/interpreter/bytecodes.h:169`. This port follows explicit per-site slot addressing and bytecode-shared runtime feedback; it does not copy V8's tagged-heap representation or GC model.

Eight executable property instructions now append a little-endian u32 slot index: `get_field`, `get_field2`, `get_length`, `get_array_el`, `get_array_el2`, `get_array_el3`, `put_field`, `put_array_el`. Named instructions with an atom occupy nine bytes; implicit-length and keyed instructions occupy five. Slots are dense in final instruction order. Opcode numbers and stack/ownership effects remain the same.

`IC(...)` in `quickjs-opcode.h` is the shared registry marker. Parser/intermediate bytecode keeps its original operand sizes for peephole pattern matching. `final_opcode_info` includes the extra four bytes for all executable consumers, including C, atom traversal, serialization and disassembly. The compiler inserts slots after instruction rewrites, before final jump shortening and source-map compression. It relocates relative branches, label/jump records and source PCs together. Preliminary jumps remain wide until this pass; the existing final shortener then uses actual distances. No warmed state, runtime pointers or layout identities appear in serialized operands.

The runtime vector has a 24-byte header and 64-byte slot stride. Its allocation is `24 + 64 * slot_count`; the former byte-sized-PC directory and unsigned biased pointer are removed. A native entry decodes the slot once, loads the owning bytecode's vector, checks `index < slot_count`, and computes `vector + 24 + (index << 6)`. Ordinary IR performs all feedback and heap accesses. Common hits require no C call. The current frame still supplies the owning bytecode; a separate feedback-frame-pointer optimization is not part of this change.

Allocation remains lazy. Closures sharing bytecode share its vector; serialization/reading starts with a fresh vector. Disabled optional allocation uses the existing empty descriptor, with zero slots, so a failed optimization does not introduce repeated C calls or change pending exceptions. Existing weak shape/prototype cells, atom ownership, promotion and eviction protocols remain in place. Cold recording also decodes the slot directly instead of binary-searching PCs.

Keyed instructions now have stable slot operands and preserve their existing dense/typed-array fast paths and semantic fallbacks. This is addressing infrastructure; it does not claim completion of keyed feedback execution.

## Format and correctness

Serialized bytecode version is now **6**. Version 5 fails the existing explicit version check; it is not silently reinterpreted or rewritten in place. Regenerate embedded bytecode and offline benchmark inputs with the new compiler. The validated CLI images regenerate their REPL through the new `qjsc`. ROM loading still uses the standard atom-relocation decision: a genuine unrelocated ROM test confirms that preparation/execution leaves the input buffer unchanged.

Validation includes:

- C and both native modes: 52,658 end-to-end encoding checks over real compiler output. These cover branches crossing compact widths, catch/finally, `with`, dense slot numbering, source PCs, endian roundtrip, fresh vectors, version rejection and real ROM input.
- Old-baseline source-position comparison: three property sites remain at `2:3`, `3:3`, `4:10` after relocation.
- 188 generator/ABI/object-audit tests, including removed/forged bounds, index, stride, base and decoder mutations. Actual native-object audits report zero normal calls.
- Existing feedback (129), layout (906), named (242), prototype (582), megamorphic (577), getter, ownership, differential, builtin and frame tests pass in their applicable modes.
- ASan C-engine builds pass the new encoding checks in both native modes. Support objects and generated machine code are not ASan-instrumented.
- C and both native modes complete the pinned test262 corpus: 19/52,644 errors, 47 excluded, 903 skipped. Error records are byte-identical to frozen pristine upstream; no new exclusions or expected errors.

## Size and performance method

The original 21 Octane sources retain their original hashes, checks and scoring. Ordinary/cached compilers produce byte-identical version-6 inputs. The corpus still contains 6,976 functions and 114,159 property sites. Serialized total size increases from 20,341,830 to 20,802,199 bytes (+2.26%). Executable code grows by 459,829 bytes: 456,636 operand bytes plus branch-width changes.

If every property-bearing function prepared its vector, old metadata capacity would be 15,217,100 bytes (56-byte slots, 40-byte headers and per-byte directories); new capacity is 7,451,760 bytes, −51.03%. This is a static all-vectors capacity comparison, not a claim about observed peak RSS or total heap size.

Full timing uses three serial rotating rounds of accepted baseline, shared-megamorphic parent and explicit-slot implementation in both ABIs. Old engines load the frozen version-5 inputs; the new engine loads version-6 inputs compiled from the identical sources. No compilation, profiling or correctness suite overlaps timing. Use same-batch contrasts for attribution; do not subtract unrelated historical scores.

Three-round official total geometric means:

| Mode | Accepted baseline | Shared-cache parent | Explicit slots | Versus parent | Versus accepted |
|---|---:|---:|---:|---:|---:|
| Plain | 8227.98 | 7980.99 | 8043.31 | +0.78% | −2.24% |
| TOS cache | 8931.25 | 8440.97 | 8498.89 | +0.69% | −4.84% |

Throughput-only changes versus parent are +0.35%/+1.15%. Median peak process RSS changes −3.21%/−3.87%; the static metadata-capacity comparison above is a separate measure. Every run completes all original checks and loads 21 bytecode files, zero source files. No samples are discarded.

Per-component changes against the shared-cache parent (plain/TOS):

| Component | Plain | TOS |
|---|---:|---:|
| Box2D | +3.45% | +2.09% |
| CodeLoad | -11.87% | -9.43% |
| Crypto | -0.96% | +1.24% |
| DeltaBlue | +1.62% | +2.71% |
| EarleyBoyer | +0.01% | +0.79% |
| Gameboy | +1.03% | +0.71% |
| Mandreel | +0.65% | +0.41% |
| MandreelLatency | -0.19% | -1.28% |
| NavierStokes | -1.05% | +0.07% |
| PdfJS | -0.08% | -0.10% |
| RayTrace | +2.49% | +4.21% |
| RegExp | +0.91% | +1.56% |
| Richards | +4.69% | +5.12% |
| Splay | +2.01% | +1.61% |
| SplayLatency | +8.51% | -4.08% |
| Typescript | +4.66% | +4.54% |
| zlib | -1.15% | +2.49% |

The RayTrace empty-receiver churn identified in `MEGAMORPHIC.md` is a separate, still-unfixed cause of cold recording; removing PC-directory lookup alone does not repair it.


CodeLoad regresses in all three paired rounds (−11.87%/−9.43% overall against parent). A separate diagnostic, run after all production timings and correctness suites, clocks compiler phases without changing production images. Parent/vector compile different adaptive counts, so phase totals and diagnostic scores are not acceptance measurements. Per completed function, resolver time is about 996/1674 ns: emission 559/557 ns, new encoding 0/576 ns, branch shortening 51/142 ns, source mapping 342/335 ns. The new encoding phase accounts for 34.43% of the vector resolver's measured time. This directly identifies added compiler work; it does not yet prove how much can be removed by a particular fix. Prioritize its allocation/copy work and the additional shortening work before baseline promotion. Diagnostic snapshots add no JS owners or cache-hit instrumentation.

Evidence: [evidence/feedback-vector](evidence/feedback-vector), including all samples, input/source hashes, compiler-phase clocks, audits and exact test262 error records. Production images remain frozen in `.obj-ic-vector`. No performance baseline is promoted by this checkpoint.

A later [partial compiler-allocation repair](ENCODING-COST.md) is retained. Its isolated CodeLoad results are separate from the full-suite scores above.
