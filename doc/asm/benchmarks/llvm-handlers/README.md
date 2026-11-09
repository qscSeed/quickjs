# LLVM handler migration evidence

Reference behavior: `21542da`; generated implementation: `6ef1927`.
All engine and benchmark C code uses `-O2`; benchmark binaries have no trace,
sanitizer or LTO. Apple Clang 21 on Apple Silicon/macOS is the tested platform.
The original working tree's uncommitted changes were not copied into this branch.

## Correctness and ABI

[validation.json](validation.json) records ordinary/cached/C differential checks,
raw bytecode, ownership, interrupt and internal-call checks, ten upstream suites,
sanitizer limits, and object audits. Each production mode has 250 distinct
handler addresses and 237 normal handlers with private dispatch, without the C
opcode oracle. Linux ELF assembly and all five assembler object variants compile.
Linux runtime execution and full Test262 are not claimed.

The known `test_for_await` failure is present in both generated modes, sanitizer
runs and default C. The complete `make test-asm` target exits nonzero there; its
failure was not suppressed. The raw bytecode, ownership, interrupt, call and
16,399-case differential suites preceding it pass.

[register-alias-identity.json](register-alias-identity.json) records identical
ordinary/cached text sections across the mechanical adoption of shared register
aliases. It compares stage 3 to stage 4; it does not claim identical code across
the semantic migration or later operand-interface optimization.

## Performance method

[stage2-serial](stage2-serial) is the three-round fixed-work comparison after the
first seven migrated opcodes. All variants consume identical serialized Richards
and Typescript inputs through the existing offline loader. Compilation did not
overlap these checked-in serial measurements.

Final full-suite measurements use the existing 21-file Octane bytecode loader,
frozen ordinary/cached reference and generated binaries, three rotated serial
rounds, fresh processes, and the standard warmup/scoring. All expected benchmark
results and backend/load counters must pass. Dynamic eval/new Function inside
the unmodified workloads remain enabled. Binary/source/bytecode hashes and power/
thermal state are retained. These are local performance observations.

The first full diagnostic exposed extra eager conversions and GPR/FP shuffles in
float-heavy arithmetic. It was stopped and excluded from acceptance. The accepted
IR uses guarded typed operand reads with the VM register interface and fixed
result registers. The exploratory overlapping-build run and isolated hotspot
checks are also excluded from the final acceptance comparison.

## Full-suite results

[All per-component medians](full-octane/comparison.md) and
[all 12 successful runs](full-octane/runs.json) retain the complete comparison.
Scores are higher-is-better. Three-round total-score medians are:

- Ordinary: baseline 7628, LLVM 7840, +2.78%. Total-score CV: baseline 0.25%, LLVM 1.52%.
- Cached: baseline 8040, LLVM 7975, -0.81%. Total-score CV: baseline 0.97%, LLVM 1.86%.

These local measurements do not establish a general speedup. Component
regressions remain and must be considered in later migrations:

- Ordinary: NavierStokes -10.20%, PdfJS -0.77%, zlib -0.22%.
- Cached: NavierStokes -6.62%, EarleyBoyer -3.02%, Crypto -2.48%, CodeLoad -2.21%, zlib -1.98%, PdfJS -1.51%, Splay -0.70%, RegExp -0.63%.

The ordinary numeric result interface still moves FP results into the common
x0/x1 result pair before materializing them; a future mode-specific store
continuation could remove that transfer. This is a source-level optimization
candidate, not a measured attribution of the remaining component gaps. Keep
these recorded regressions as comparison gates for the next handler family.
