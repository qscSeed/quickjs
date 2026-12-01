# Shared megamorphic implementation checkpoint

Parent: `adf6fef`. Accepted baseline remains `68a1166`; this checkpoint fails performance acceptance.

The runtime owns a lazy 98,304-byte primary/victim table, with separate named load/store namespaces. Generated ordinary IR probes both buckets using non-reused layout ID, exact key and class/kind guards. Entries retain atoms and dependency bookkeeping, never receivers, prototype objects or values. Promotion publishes the existing four handlers; replacement, eviction and shutdown release all owners. Runtime memory reporting includes the table and shared validity cells. Both generated ABIs use the same operations; actual-object audits report zero normal calls in generated handlers.

Validation: 577 directed megamorphic checks in each native mode and each ASan C-engine build; 186 generator tests. Existing smoke suites pass. Full pinned test262 in both native modes has the same 19/52,644 errors, 47 exclusions and 903 skips as pristine upstream, with byte-identical error records. No new exclusions.

Three serial alternating non-PGO/non-LTO original-bytecode Octane rounds:

| Mode | Accepted baseline GM | Current GM | Change |
|---|---:|---:|---:|
| Plain | 8303.21 | 8044.29 | −3.12% |
| TOS cache | 8951.20 | 8487.83 | −5.18% |

Throughput-only totals also regress (−3.09%/−5.54%), so this is not explained by latency noise alone. Isolated Gameboy improves +5.84%/+4.65% against the parent prototype checkpoint, but remains below the original baseline. Full-suite RayTrace regresses −24.17%/−29.17%.

A separate diagnostic build, run after timing, instruments cold recording only. RayTrace has 7,749,464 named-load misses, including 6,259,838 `initialize` misses (80.78%). Every such receiver has zero own properties; all select a prototype field. Across 14 stable prototype/layout groups, all 6,259,824 successive root IDs strictly increase (none repeat). A larger root-ID cache cannot reuse these entries. Repair this structural empty-receiver case; do not attribute its entire score loss without an ablation. Do not use the diagnostic score as timing evidence.

Evidence and source hashes: [evidence/megamorphic](evidence/megamorphic). Production artifacts remain frozen in `.obj-ic-mega-v2`. This commit is a reviewable implementation checkpoint, not a promoted performance baseline.

Following user direction, executable/serialized bytecode layout may now change to carry explicit feedback operands, following V8 feedback vectors. Preserve semantic behavior, source/branch mappings, fresh feedback on roundtrip and explicit version handling; byte-for-byte compatibility with old bytecode is no longer an implementation constraint. Keyed integration, applicable store transitions and whole-suite acceptance remain outstanding.
