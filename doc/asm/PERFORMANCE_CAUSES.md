# Pristine QuickJS baseline and ARM64 regression analysis — 2026-11-08

This report describes initial commit `722b69f`, before the native fast-path
and ownership changes. Code references below are historical and line numbers
may have moved. Current implementation and measurements are recorded in
[OPTIMIZATION.md](OPTIMIZATION.md).

## Backend identity

The previous experiment did **not** use the property/bytecode IC branch.
It used `bellard/quickjs` at `7d1c13c5d8f8c6b32893786ed35cdcebd88194d2`, with
the assembly patch enabled or disabled. There are no `get_field_ic`,
`get_field2_ic`, or `put_field_ic` instructions in this interpreter.
The directory name `quickjs-ic-bench` is an artifact location, not engine identity.

For this follow-up, the C baseline was rebuilt from a pristine `git archive
HEAD` tree. All 109 tracked files were verified byte-for-byte against the
commit before linking. Its engine archive has no assembly patch and no IC
changes. A host-only `JS_GetInterpreterBackend()` shim supplies an identity
label to the common loader; it changes no original engine code.
The ASM executable is byte-for-byte identical to the previous experiment.

Both compilers independently generated identical bytecode for all 21 Octane
files. The actual runtime input is the same shared bytecode directory as before;
no external JS source is read. Intrinsic dynamic eval in the suite is unchanged.

## Fresh five-round result

All ten serial, alternating-order runs passed every suite and loader check.
Both use `-O2`, 16-byte JSValue, 8 MiB stack, no trace/sanitizer/LTO.

| Metric | Pristine C | ASM |
| --- | ---: | ---: |
| Median total score | 7389 | 6260 |
| Score range | 7358–7409 | 6236–6283 |
| Score CV | 0.25% | 0.34% |
| Median process time | 63.54 s | 69.85 s |

ASM/C score ratio is **0.847x (-15.3%)**.
The earlier patched-but-C baseline scored 7396; pristine C scores 7389.
That small difference is within the observed run-to-run variation and does not
change the regression conclusion. Full component scores are in
`quickjs-ic-bench/arm64-original-bytecode-20261108/comparison.md`.

## Confirmed implementation differences

### Property and array fast paths were not preserved

[Original C property handler](/Users/wangyimin/workspace/meituan/quickjs/quickjs-interpreter.inc:1373) performs the
normal object/prototype lookup inline with `find_own_property`; ordinary data
properties can complete without a generic property-runtime call. This is
ordinary inlining, **not an inline cache**: lookup still happens on each access.

[ASM get_field](/Users/wangyimin/workspace/meituan/quickjs/quickjs-asm-properties.S.inc:677) always calls
`js_asm_rt_get`, which invokes `JS_GetPropertyInternal`. It then saves the
result on the machine stack and calls `js_asm_free_value` before replacing
the operand. `put_field` similarly uses the generic setter for the common case.

The [C array handler](/Users/wangyimin/workspace/meituan/quickjs/quickjs-interpreter.inc:1658) has a direct dense-array
integer-index path. [ASM get_array_el](/Users/wangyimin/workspace/meituan/quickjs/quickjs-asm-properties.S.inc:715)
always enters `JS_GetPropertyValue`; the setter likewise enters the generic
value setter. These changes add C ABI transitions, generic checks and result
preservation around cases that originally stayed in the interpreter.

### Reference-count and closure-slot operations cross C boundaries

Original `JS_FreeValue` is inline: its common reference-count decrement does
not call a separate function; actual destruction is the cold call.
[VALUES_FREE](/Users/wangyimin/workspace/meituan/quickjs/quickjs-asm-values.S.inc:20) calls `js_asm_free_value` for
reference-counted values before knowing whether destruction is needed.
Several property handlers use `PROPS_FREE` unconditionally, even when the tag
check inside the C helper will do nothing. Calls also publish PC/SP and may
require saving/reloading intermediate results.

Original closure access directly reads `var_refs[index]->pvalue` and duplicates
its value inline. ASM accesses it through
[js_asm_get_var_ref_slot](/Users/wangyimin/workspace/meituan/quickjs/quickjs-asm-bridge.inc:142). That extra call is
confirmed structurally, but its full-suite cost has not been isolated.

### Dispatch and instruction selection still have costs

The original `DIRECT_DISPATCH=1` handlers already use computed-goto; they do not
make one C function call per opcode. Its compiled dispatch loads the opcode,
loads a pointer from the table and branches. ASM's relative table adds a
base-address addition. The table is smaller, so this is a code/data tradeoff;
no branch/cache-counter evidence establishes its net cost here.

The handwritten [get_loc0…3](/Users/wangyimin/workspace/meituan/quickjs/quickjs-asm-base.S.inc:155) handlers emit
`mov + add + ldp` for a fixed slot where a fixed-offset `ldp` is sufficient.
The assembler does not remove these redundant instructions as a C optimizer
would. The ASM also has no top-of-stack cache: arithmetic results are written
back to value-stack memory. This is unrealized optimization potential, not
proof that stack caching explains the measured regression.

## Separate sampling evidence

After all timing runs completed, `/usr/bin/sample` sampled each backend for
12 seconds at 1 ms intervals, then the diagnostic process was intentionally
terminated. Both windows cover early Richards/DeltaBlue/Crypto/RayTrace work;
these are **not full-suite profiles or additional accepted timing runs**.
Main-thread sample counts are 10147 C and
9829 ASM. Flat/leaf counts and shares:

| Function | Pristine C count / share | ASM count / share |
| --- | ---: | ---: |
| `JS_GetPropertyInternal` | 236 / 2.33% | 1313 / 13.36% |
| `JS_GetPropertyValue` | 273 / 2.69% | 489 / 4.98% |
| `JS_SetPropertyInternal` | 234 / 2.31% | 334 / 3.40% |
| `js_asm_free_value` | not a separate original-C function | 391 / 3.98% |
| `js_asm_free_range` | not a separate original-C function | 193 / 1.96% |

The generic property getter and extra release helpers are visible hotspots,
supporting the source-level diagnosis. The C interpreter's corresponding
inlined work is attributed to `JS_CallInternal`, not separate helper symbols.
Some ASM handler symbols collapse to `<deduplicated_symbol>` in Apple's report;
no claim is made about their individual shares. Sampling shares cannot be
subtracted to assign percentages of the overall score loss. A causal breakdown
would require controlled ablations or additional counters.

## Optimization order suggested by this evidence

1. Restore the original ordinary-property and dense-array fast paths in ASM;
   use C only on misses, accessors, exotic objects and other complex cases.
2. Inline the common reference-count decrement and closure-slot address loads;
   retain the C destruction/reentry boundary with the same ownership ordering.
3. Remove redundant addressing and repeated state synchronization on safe paths.
4. Then measure top-of-stack caching, fusion and dispatch-layout changes.

No optimization was applied during these measurements. That initial backend was
functionally broad but did not yet match the original interpreter's hot paths.

## Raw evidence and reproduction

Under `quickjs-ic-bench/arm64-original-bytecode-20261108/`:

- `baseline.json`: exact original commit, source verification and archive hash.
- `metadata.json`, `manifest.json`: builds, bytecode and binary identities.
- `runs.json`, `summary.json`, `comparison.md`: all five paired rounds.
- `profiles/metadata.json`: exact sampler commands, excluded from timing results.
- `profiles/c-sample.txt`, `profiles/asm-sample.txt`, `profiles/flat-summary.json`.
- `profiles/original-disassembly.txt`: original computed-goto dispatch.

The existing `tools/bench-octane-bytecode.py` runner was reused. The C archive
comes from `.obj-original/source/libquickjs.a`, built with the original Makefile.
The same C host loader and the unchanged ASM executable were used in both
comparisons. The engine working tree was not switched or overwritten.
