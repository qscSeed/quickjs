# Handler compiler validation

Date: 2026-11-09, Apple Silicon/macOS, Apple Clang 21.0.0.
Native-code checkpoint: `3e32895` on `refactor/aarch64-llvm-handlers`.
A subsequent CLI inspection-only fix is `8fa09c3`; it changes no handler code.
The previous extracted-fragment checkpoint is `24a76ad`.

This validates the new compiler and the existing 28 migrated runtime slots,
not all 250 handlers' semantics. Another 222 slots remain handwritten.

## Correctness

| Configuration | Differential cases | Raw bytecode | Ownership | Interrupt/reentry | JS call checks | Upstream suites |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Plain | 16,399 | 9,101 | 244 | 34 | 210 | 10 |
| Cached | 16,399 | 9,101 | 244 | 34 | 210 | 10 |
| Cached, profile-use | 16,399 | 9,101 | 244 | 34 | 210 | 10 |
| Cached, ASan + UBSan C runtime | 16,399 | 9,101 | 244 | 34 | 210 | — |
| Trace, plain storage | 16,399 | 9,101 | 244 | 34 | 210 | — |

All listed checks pass. The differential checksum is `3225258874` in all
configurations and default C. The directed ASM suites before the complete
integration test also pass. The sanitizer run reports no ASan/UBSan diagnostic;
LLVM-generated handler memory accesses themselves are not sanitizer-instrumented.

The complete `test-asm` target still exits unsuccessfully at the known
`test_for_await` close-order failure:

```text
expected: next,close-start,close-end,after
got:      next,close-start,after
```

It is reproduced on the default C interpreter in this checkout. It is not
counted as a passing integration test or hidden by changing the runner.
Full Test262, ELF runtime execution and actual unwinder execution were not run.
Trace execution observed 200 of the 249 valid opcodes across the selected tests;
registry/object checks establish 250 distinct entries, not full behavioral coverage.

## Compiler and object checks

All 35 compiler/CLI tests pass. Deliberately invalid descriptions exercise types,
SSA/dominance, CFG merges, tag guards, borrowed escape, retain provenance, leaks,
slow-boundary ownership and stale/corrupt artifacts. Mutation of real native
instructions confirms rejection of protected-register writes, a `BL`, and an
undeclared operand-stack store. Native ELF tests include counter relocations
and separate function sections. The ELF assembly root also compiles and its
combined registry with generated profile-use objects defines all 250 entries.

Both plain and cached generated objects pass instruction/relocation audits with
zero handler calls and zero returns. Release cached code has 99 explicit
private dispatch exits across 56 generated functions; profile-use has 98 after
optimization. The complete linked executable has 250 distinct normal handler
addresses and 237 normal handlers with their own dispatch site.

The native DWARF line table points to `operations.py`; a source-map JSON is
also generated. Inherited root CFI is checked for each handler (28 plain or
56 cached FDEs). Size-preserving metadata normalization moves root rules to
entry PC zero without modifying code or relocations. This static check does
not replace runtime unwind testing.

PIC/debug/non-LTO/fuzz assembly variants build and link the copied audited
native object. Deleting both native object and generated bridge include,
then rebuilding with parallel Make, recreates an object with identical SHA-256.
The default C build and its ten upstream suites pass with
`LLVM_CLANG=/nonexistent/clang`, confirming no handler-toolchain dependency.

## PGO

The supported end-to-end workflow was exercised with standard Clang
instrumentation and `llvm-profdata`:

1. Build `ASM_PGO_GENERATE=y` and link its profiling runtime.
2. Run `tools/handlerc.py train` on differential/property/numeric tests; 56
   generated records exist and 34 have nonzero counts.
3. Train a frozen instrumented runner on all 21 offline Octane bytecode files;
   56 generated records exist and 53 have nonzero counts.
4. Build `ASM_PGO_USE=.../final-octane.profdata` and rerun the correctness suites.
5. Consume the same standard profile in a little-endian AArch64 ELF cross build
   and audit its emitted object, including LLVM's hot/cold text sections.

Release and profile-use objects contain no profile counters; training retains
standard counter sections. Machine outlining is explicitly disabled and the
no-call/private-ABI audit is rerun for every build mode. This needs no LLVM
source changes. Profiles from a different function/CFG still need normal LLVM
compatibility checks.

The PGO performance variant below is trained on the measured Octane inputs;
there is no held-out-workload or general application speedup claim.

## Performance

Three-round serialized comparison of frozen executables, rotating run order,
uses the same existing 21-file offline-bytecode Octane runner. No compilation or
other test process is run alongside the benchmark. Scores are higher-is-better.

| Variant | Old median | New median | Change | New CV |
| --- | ---: | ---: | ---: | ---: |
| Plain | 7634 | 7730 | +1.26% | 1.97% |
| Cached | 8037 | 8043 | +0.07% | 2.45% |
| PGO cached vs new unprofiled cached | 8043 | 8018 | -0.31% | 0.48% |

All 15 runs are valid: 21 bytecode files loaded, no benchmark source files
loaded, complete expected score sets and zero runner exit codes. Ordinary and
cached baselines are the previous generator's accepted frozen binaries, not the
all-handwritten or C baselines. Native handler generation changes no C services.

The plain median improves 1.26% and the cached median is essentially unchanged
(+0.07%). Run-to-run variation is material: plain scores are old
`7669, 7445, 7634` and new `7731, 7470, 7730`; cached scores are old
`8037, 8077, 7740` and new `8050, 8043, 7710`. Three local rounds do not establish
a stable application-wide speedup. PGO has no total-score benefit in this run:
its median is 0.31% below the new unprofiled cached build (0.24% below the
previous generator's cached median).

Component medians are mixed. Plain NavierStokes improves **13.52%**, but
Box2D regresses **5.17%** and DeltaBlue **3.15%**. Cached zlib regresses **2.08%**
and MandreelLatency **1.90%**; Typescript improves **2.13%**. PGO has further
tradeoffs (SplayLatency **-4.90%**, Box2D **-2.01%** relative to new cached).
Splay/latency scores in particular fluctuate. These component regressions remain
visible; this checkpoint is a maintainability/compiler result, not an all-suite
performance win.

Full component medians, all three values, ratios and CVs are in
[`summary.json`](benchmarks/handler-compiler-20261109/summary.json).


## Evidence

[Raw records and compact manifests](benchmarks/handler-compiler-20261109/README.md)
include correctness logs, checksums, native-object/unwind audit summaries,
profile training commands/counts, benchmark input/binary/source hashes and
per-run/per-suite scores. Local binaries, raw profiles and complete generated
bundles are retained under `.obj-handlerc-evidence` and the separate object
directories in this worktree; they are not committed as build products.
