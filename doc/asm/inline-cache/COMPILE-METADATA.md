# Compile feedback layout before execution

This stage follows `78b282a`. The final bytecode writer emits the dense slot
index already carried by each property instruction and, at the same time,
packs its slot kind into immutable function metadata. Four property kinds use
two bits per slot. The exact slot count occupies existing AArch64 function
header padding; packed kinds follow the instruction bytes in the same function
allocation. Property names remain in their existing atom operands.

Lazy feedback allocation now reads the count, allocates the vector and iterates
only the packed kinds. Both complete runtime bytecode walks are removed. The
vector contains no PC-to-slot directory, per-slot PC, duplicate name or opcode.
Cold recording can still decode the slot operand of the single current
instruction. Hot handlers use the existing direct slot index; there are no new
per-bytecode calls, registers or hot-path instructions for metadata creation.
The runtime slot remains 64 bytes with the primary handler at offset 16.

Compilation reserves the metadata buffer before final emission transfers atom
ownership. A conservative bound is accumulated in the existing variable
resolution pass, including optional chaining and folded array stores; final
emission publishes the exact count. This adds no compiler traversal. Injected
allocation failure originally exposed an un-emitted atom leak in the prototype;
the reservation and regression test preserve the original bytecode and release
both atom references correctly on failure.

Serialized bytecode is **version 7**, and the private assembly contract is
version 11. Old version-6 `.qbc` files must be regenerated. The wire header
contains the count and the wire body includes packed kinds. The reader validates
kinds, dense indices, bounds and padding during its existing atom relocation
pass, without adding another bytecode traversal. ROM loading retains immutable
metadata in the input buffer; warmed vectors remain unshared runtime state.

## Validation

- New metadata regression: 225 checks in ordinary, cached and C execution.
  A protected instruction page proves lazy allocation does not read bytecode.
  Cases cover ROM input, mixed kinds, corrupt kinds/padding/count/indices,
  all truncated prefixes, malformed dynamic-name atom cleanup and compiler OOM.
- Complete directed suites pass in all three modes, including 53,563 bytecode
  checks and existing ownership/prototype/transition/getter tests.
- Final metadata tests pass ASan with default and zero quarantine in all three
  modes (six ASan runs). Earlier broader bytecode/metadata ASan runs are retained
  separately; generated native loads themselves are not ASan instrumented.
- All three full pinned test262 runs reproduce the **exact upstream failure
  records**: 19/52,644 errors, 47 excluded, 903 skipped; no new failures.
- Generator: 200 tests pass; both native layout/frame/object audits pass.
  Cached standard profile generation, training, merge and use pass semantics.
- All 21 benchmark files generate identical v7 images across the three modes.
  Recursively comparing real compiler instruction bodies, frame sizes and
  constant-pool tag structure against the parent, after normalizing atom IDs
  to their names, gives identical 7,755,468-byte dumps. Serialized files differ
  intentionally because the schema now contains metadata.
- qjsc and REPL bytecode are regenerated for v7 and checked in all three modes.

## Three-round targeted performance gate

Non-PGO, non-LTO, original Octane workloads, 36 serial isolated processes,
rotating variant order. Parent uses frozen version-6 inputs; candidate uses
version-7 inputs compiled from identical sources. No scored runs overlap builds,
tests or profiles. AC power, caffeinate, unchanged source/binary hashes and no
sleep/wake are checked; all 12 process-watch observations report zero VS Code
search processes. All samples are retained. These are isolated suite scores,
not a full Octane score or a direct measurement of vector allocation alone.

| Suite | Ordinary geometric-mean change | Cached geometric-mean change |
|---|---:|---:|
| CodeLoad | +0.36% | -0.09% |
| Typescript | -0.28% | -0.62% |
| Gameboy | -0.03% | -0.39% |

Ordinary Typescript is lower in all three pairs (-0.20%, -0.31%, -0.33%); do not
label that result as a proven speedup or automatically dismiss it as noise.
Cached Typescript pairs are +0.46%, -2.57%, +0.27%; cached CodeLoad/Gameboy also
change sign. The stage demonstrably removes initialization scans, but these
measurements show no material suite-level gain. Keep the architectural change
as the requested baseline and retain the remaining performance question. A
later integrated full-suite gate must not reuse the preceding stage's totals
as if they measured this implementation. The overall IC performance goal stays
open, including the earlier cached Typescript gap against the original engine.

Scripts, hashes, correctness records and every targeted score are archived in
[evidence/compile-metadata](evidence/compile-metadata/provenance.json).
