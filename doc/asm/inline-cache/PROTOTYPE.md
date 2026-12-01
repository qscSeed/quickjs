# Guarded prototype, getter and missing-result handlers

This is an implementation checkpoint after `c655c62`, not final performance acceptance of `PLAN.md`. Named loads now execute real prototype/accessor/missing handlers instead of recording those cases as permanent generic fallbacks. The accepted pre-IC performance baseline remains `68a1166`. Shared megamorphic caching, keyed integration, applicable store transitions and integrated performance acceptance remain incomplete.

## Representation and invalidation

A handler describes an own field, writable own store, prototype field, getter, missing result, the actual default TypedArray length intrinsic or a semantic fallback. Results and receivers are never cached. Root layout identities remain non-reused. A weak validity cell contains a validity flag, a weak holder and intrusive dependency nodes attached to ancestor shapes; the TypedArray intrinsic additionally watches its root shape. The current live receiver's layout/class guards plus a still-valid dependency chain prove the weak holder reachable before its property storage is read. A valid bit alone does not prove that an arbitrary stale holder is live.

Before a structural mutation or object transition, dependencies on the old shape become invalid and detach. This includes ordinary additions/deletions/descriptor updates, compaction, reallocation, cloning, prototype replacement and freeing. The path which reuses an already-hashed destination shape invalidates the old dependencies before switching the object to that destination. Updating a shared shape can conservatively invalidate other objects using it. Dependency lists are initialized on new shapes and are not copied into cloned shapes.

Same-kind getter replacement intentionally keeps its layout identity. Generic getter hits load the current getter, but the default TypedArray intrinsic omits that load; getter/setter replacement therefore invalidates dependencies before releasing the previous accessor. The intrinsic is selected by the actual C getter identity, class and cproto, after a no-callback classification of the complete chain. Root shadowing and chain changes invalidate that assumption. Every hit reloads the view's current count, including resize/detach zeroes; no numeric length is cached.

Cells own bookkeeping, never objects or property values. Handler copies retain keys and cells; replacement retains incoming metadata before clearing old metadata so an aliased source survives. The inline primary polymorphic mirror is borrowed and the array owns its entry. Cell release unlinks remaining nodes from live shapes; invalidation clears weak node backlinks before a shape can be freed. Function memory reporting includes cells and dependency storage, divided among owning handler references. Optional recording allocation failures preserve a pending exception and keep semantic fallback usable without repeated allocation attempts at a matching site.

The private ABI is version 8: JSShape/hash-table tail is 72 bytes, handlers 32 bytes, and a slot's polymorphic pointer is at 48. Generated layout definitions and C static assertions agree. Bytecode, serialized pointers/offsets, JS frame/register conventions and feedback pointer offset remain unchanged.

## Generated execution

The own-data primary path remains in the main handler. A matching root layout/class with another handler kind jumps to one shared typed native continuation per opcode, used by both stack ABIs. The cached entry first materializes its original receiver. This continuation validates a nonnull cell before a weak-holder read, then reads current property storage and the cached slot index. Data results are retained before receiver cleanup; getters are retained before polling/callbacks and use the existing selected-getter call/result protocol with the original receiver. Receiver-preserving method reads keep that receiver for the subsequent invocation. Missing handlers return undefined. Invalid cells record a fresh descriptor at the existing cold C boundary and resume the shared lookup; unsupported cases jump to existing IR lookup.

Memory reads are ordinary LLVM loads. Hit paths add no normal function calls or bytecode-level C calls; existing JS/native getter invocation and last-owner destruction retain their existing boundaries. The verifier checks root layout/class/nonzero guards and metadata origin on the special handoff, and rejects missing/forged nonnull/live-cell proofs before a weak-holder load. Cold exits must preserve the original decoded atom.

## Correctness evidence

- Both native modes pass 581 new engine checks. Temporary holder hash-bucket ablation proves prototype data/getter/intrinsic hits bypass lookup. A temporary scalar descriptor, restored before any subsequent JS work, distinguishes a missing-result cache hit from generic lookup. Checks cover current-value reloads, shadowing, deletion/re-addition, resizing/compaction, prototype replacement, reused hashed transitions, same-kind getter replacement, original-this method/getter calls, getters deleting their own descriptors, GC, weak dependency unlinking, aliased metadata replacement, polymorphic promotion/cleanup, memory accounting and optional allocation failure with a pending exception.
- The 581 checks also pass in each mode with an ASan-instrumented C engine. Support archives and generated handlers are not sanitizer-instrumented; this is not a claim of a fully ASan-instrumented whole suite.
- All 182 generator/ABI/object tests pass. Normal objects contain zero normal calls (695 ordinary / 956 cached generated functions). Negative tests remove validity/class guards, forge a cell and change decoded atoms.
- Existing native checks pass in each mode: feedback 129, shape layout 906, named IC 242, C getter frames 235, prototype lookup 61 and ownership 421. Existing JS getter/rest/differential/property/builtin/frame/apply checks pass; differential output remains 16,399 cases with checksum 3225258874. `make test-ic` also passes in C mode, where native execution checks explicitly skip.
- Fresh full test262 executions in both modes finish with 19/52,644 errors, 47 excluded and 903 skipped. Each starts with an empty error file; resulting errors match the pristine upstream error file byte for byte. No introduced failure or crash was found.

Raw build/test output, hashes, actual disassembly and scripts are retained under `evidence/prototype/`.

## Performance and remaining hot paths

A separate isolated Gameboy comparison uses the original 21 bytecode files and checks, three serial rotating rounds for both modes, equal untimed page warmups and no PGO/LTO. Compilation, functional tests and profiling do not overlap timing. This is an isolated component measurement, not a new whole-Octane score. All samples, power/thermal state and process resource output are retained.

| Mode | Pre-IC baseline | Named-only checkpoint | Prototype handlers | vs named-only | vs pre-IC |
|---|---:|---:|---:|---:|---:|
| Ordinary | 24118.14 | 21219.18 | 21489.30 | +1.27% | -10.90% |
| TOS cached | 28139.10 | 23664.76 | 24029.86 | +1.54% | -14.60% |

Values are geometric means of three official isolated Gameboy scores. All ordinary paired changes vs named-only are positive; cached changes are +1.71%, +0.18%, +2.75%. This improvement does not repair the original regression or advance the accepted baseline. No claim about the new whole-suite total is made. The last whole-suite measurement belongs to the named-only checkpoint in `ACCEPTANCE-20261201.md`.

A subsequent, separate diagnostic instruments only the cached generated handlers with standard Clang IR profiling and runs Gameboy once. Its score is **not timing evidence**. Raw counter addresses in instrumented IR map exact executed exits/critical edges to `llvm-profdata show --counts` records. The 107,187,417 cached `get_field` exits partition as follows:

| Path | Executions | Share |
|---|---:|---:|
| Own primary hit | 16,636,334 | 15.52% |
| Own secondary polymorphic hit | 37,101,971 | 34.61% |
| Special primary/secondary handoff | 1,549,970 | 1.45% |
| Megamorphic state → old lookup | 51,887,018 | 48.41% |
| Cold recording exits | 12,124 | 0.01% |

The default TypedArray length continuation records 8,315,098 intrinsic hits and three invalidation exits. The new length path is active, while nearly half of named field operations still pay IC guards and then generic lookup. Shared megamorphic handlers and the cost of secondary polymorphic hits are therefore the next concrete targets. Counts establish path frequency, not an exact attribution of the elapsed regression to each instruction.

The diagnostic intentionally avoids treating LLVM's inferred `function_entry_count` or independently scaled optimized branch weights as execution counts. For example, optimized cached get_field has inferred entry count 1 although its direct exit counters total 107 million. Raw counter-to-block/edge mappings and counter IR function excerpts are retained; profiling-quality questions about the noreturn/asm-terminal CFG are separate from the measured non-PGO regression. `profile/analyze.py` asserts each relevant counter location before reporting the partition.
