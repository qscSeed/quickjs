# Bytecode performance baseline

Compact evidence for the initial ARM64 interpreter checkpoint.

- `patched-c/`: five pairs against the patched tree with ASM disabled.
- `pristine-c/`: five pairs against verified, unmodified Bellard commit
  `7d1c13c5d8f8c6b32893786ed35cdcebd88194d2`.
- Both comparisons execute the same 21 offline-compiled Octane files.
- `runs.json` and `logs/` retain all accepted outputs.
- `pristine-c/profiles/` contains the independent sampling metadata and flat
  counts; diagnostic runs are excluded from scored runs.

Binaries, serialized bytecode, full symbolized sampling reports and build
objects remain outside this repository in the experiment directories named
in `metadata.json`. The manifests and hashes identify those inputs.
Reproduction: [Octane bytecode report](../../OCTANE_BYTECODE.md).
Cause analysis: [performance causes](../../PERFORMANCE_CAUSES.md).
