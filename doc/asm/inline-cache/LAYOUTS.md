# Shape identity prerequisite

This stage gives generated inline caches a safe layout guard. It does not yet install or execute IC handlers. Baseline interpreter semantics and bytecode format remain unchanged.

## Identity and mutation contract

`JSShape.ic_shape_id` is a runtime-local 64-bit identity. Zero means uncached. New shapes receive a fresh identity; a structural mutation invalidates the old identity even when the shape's address is unchanged. Identities are never recycled after object/shape destruction. Counter exhaustion permanently yields zero for subsequently created/modified layouts instead of wrapping and accidentally matching an old entry.

The mutation audit found these routes:

| Route | Identity action |
|---|---|
| `js_new_shape_nohash` | Fresh identity |
| `js_clone_shape` | Fresh identity after copying shape metadata |
| `resize_properties` | Fresh identity after replacing the allocation |
| `compact_properties` | Fresh identity before publishing changed slot indices |
| `add_shape_property` | Fresh identity before appending a descriptor |
| `js_shape_prepare_update` | Fresh identity before in-place descriptor deletion/change, autoinit conversion, array conversion or prototype replacement |
| `js_closure_define_global_var` | Explicit invalidation before its direct configurable-global descriptor updates, which bypass `js_shape_prepare_update` |

Reusing an existing hashed shape reuses its identity: the layout/prototype is already identical. Copy-on-write mutations preserve the other objects' old shape identity. Ordinary value updates do not change a layout identity. Replacing a getter with another getter of the same descriptor kind also leaves the layout identity unchanged, so a getter IC must reload the actual getter from the live descriptor slot rather than cache a constant callable without a separate identity/dependency guard.

A shape identity is not an object identity and does not replace class, exotic/fast-array, extensibility, bounds or buffer-state guards. Prototype caches must additionally guard their chain/dependency validity; mutating an ancestor does not automatically change a descendant receiver's shape. Cache handlers must read the current property-storage pointer and values. They cannot retain a stale `JSProperty *` across allocations or callbacks.

The new identity is placed after `JSShape.proto`, preserving the existing mask/prototype offsets. The flexible hash/property tail moves from offset 56 to 64. `contract.json` is the single source of layout constants; the generated header, C assertions and typed IR `shape.identity` field agree. Both handler modules are regenerated and audited. Generated normal-call counts remain zero (691 ordinary functions and 951 cached functions).

## Verification

`make -j4 CC=clang CONFIG_LTO= test-ic` passes 115 feedback checks and 906 layout checks on the C interpreter. Both regenerated native modes pass the same checks; their allocator runs each reuse shape addresses 254 times while identities remain distinct. Tests cover shared/in-place mutations, value-only changes, deletion/readdition, slot compaction, prototype changes/no-ops, descriptor kind/writability changes, getter replacement, lazy constructor prototypes, configurable global function declarations, GC/address reuse and counter exhaustion.

AddressSanitizer builds of the engine included in these two directed test programs also pass (115 and 906 checks). Their support archive is not sanitizer-instrumented; this is directed engine coverage, not a fully instrumented whole-suite claim. ASan's quarantine does not reuse shape addresses in these runs, while ordinary allocator runs explicitly exercise reuse.

All 175 generator/ABI/object-audit tests pass. Each native mode additionally passes 235 C getter-frame checks, 61 prototype checks, 421 ownership checks, 226 JS getter cases, 800 object-rest cases, the 16,399-case differential transcript (checksum 3225258874), 78 cached-property checks, 1,156 builtin checks, 1,792 frame-fallback checks and 44 apply checks.

Full test262 completes on the new C engine and both regenerated native modes: 19/52,644 errors, 47 excluded, 903 skipped, with failure files byte-identical to the pristine upstream baseline. No exclusions/expected failures were added. Raw summaries, failure files, build logs, generator output, source/artifact hashes and sanitizer results are under `evidence/layout/`.

## Static site-density evidence

`tools/ic-bytecode-inventory.c` reads the original serialized Octane corpus and visits bytecode constant pools without executing them. It can be built as `make CC=clang CONFIG_LTO= .obj/ic-bytecode-inventory`. The 21 original files contain:

| Metric | Value |
|---|---:|
| Functions | 6,976 |
| Functions with property sites | 6,066 |
| Bytecode bytes | 3,478,799 |
| Bytecode bytes in functions with sites | 2,139,323 |
| Property sites | 114,159 |
| Named loads / keyed loads | 54,687 / 25,064 |
| Named stores / keyed stores | 13,169 / 21,239 |
| Maximum sites in one function | 2,297 |
| Current lazy feedback storage if every relevant function is prepared | 5,576,688 bytes |
| Dense 16-bit PC-to-slot directory estimate | 4,278,646 bytes |
| Dense 32-bit directory estimate | 8,557,292 bytes |

The figures exclude runtime `eval`/`new Function` code and future polymorphic/prototype/mega allocations. This is a storage inventory, not a performance benchmark. Opcode count is 250; only six opcode values remain, and keyed/length operations have no spare immediate bytes. A blanket private-opcode rewrite is therefore insufficient for the complete IC scope while preserving existing offsets. Direct PC-to-slot side metadata is a candidate compatible with all variants. The maximum corpus slot count permits narrow indices, but a general implementation must handle oversized functions explicitly and benchmark lookup costs. The existing cold binary search must not become the permanent hot lookup.

No Octane speedup is claimed for this prerequisite stage. Executable IC hits, cold miss/update integration, prototype dependencies, shared megamorphic behavior and keyed integration remain required before final performance acceptance.
