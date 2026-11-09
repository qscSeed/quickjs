# Whole-program C + handler PGO

Date: 2026-11-09. Source checkpoint: `d0c47ef`, based on `2eccbff`.
This experiment extends PGO from generated handlers to every project C
translation unit in the selected executable. All performance groups use the
AArch64 stack-top cache, O2, no LTO and no hand-authored handler branch weights.
Remaining handwritten assembly keeps its existing implementation.

## Build interface

- `PGO_GENERATE=y`: instrument all target C files, link the standard LLVM profile
  runtime and automatically instrument generated handlers when ASM is enabled.
- `PGO_USE=/absolute/file.profdata`: apply the same profile to all target C files
  and generated handlers. Stale/mismatched C CFG diagnostics are fatal.
- `ASM_PGO_GENERATE` / `ASM_PGO_USE`: retain their existing handler-only scope.
  They cannot be combined with `PGO_*`.

Matching LLVM Clang tools are required. C-only Make configurations also accept
`PGO_*`; the existing handler training CLI specifically checks for generated
handler records. Handwritten `.S` sources and cross-build host tools do not get
C instrumentation. An instrumented qjsc adds the profile-runtime link flag when
building a standalone executable against its instrumented static runtime.

Profile contents are hashed into the configuration stamp so replacing a profile
at the same path changes the build configuration. Native modules independently
validate profile hashes and emitted machine code. Use sequential configurations
and separate object directories; top-level executables/libraries are shared.
This experiment changes neither the optimization level nor the register ABI,
and does not enable LTO.

The profile-rebuild probe confirms that an unchanged valid profile avoids C
recompilation, while replacing valid profile contents at the same path rebuilds
C code. macOS's bundled GNU Make 3.81 compares timestamps at whole-second
resolution: the probe separates replacements by 1.1 seconds. If regenerating
profiles within the same second, force the rebuild (`make -B`) or use a fresh
object directory; the usual sequential train/use workflow is much longer.

## Training and isolation

The primary workload is the existing **21-file offline Octane bytecode corpus**.
Training uses `-fprofile-generate` instrumentation, not hardware sampling.
Small auxiliary profiles come from the differential suite, raw/ownership/call/
interrupt tests and qjsc-generated hello, covering the command-line and embedded
C-test configurations as well. These are merged with Octane using standard
`llvm-profdata`. Build-bootstrap profiles are kept separate and not merged.

The merged profile records 56 generated function names (54 with nonzero
counters) and **4,971 C function names**, **1,309** with nonzero counters. A
function can have multiple matching CFG versions because test executables embed
VM code. Counter sums in the evidence combine these versions and are not call
counts or CPU-time fractions. Actual profile-use builds complete without
profile mismatch/out-of-date diagnostics.

Counter sections are present in `quickjs.o`, `dtoa.o`, `libregexp.o`,
`libunicode.o`, `cutils.o`, `quickjs-libc.o`, `qjs.o` and `qjsc.o` during training.
All target C files are built with the instrumentation flags; data-only objects
need not have counters. Release/profile-use executables have no counter section.

| Group | C runtime PGO | Generated handler PGO | Profile |
| --- | --- | --- | --- |
| `baseline` | No | No | None |
| `handler_only` | No | Yes | Merged whole-program profile |
| `full_program` | Yes | Yes | Same merged whole-program profile |

The two PGO groups deliberately use the **same** profile. Their generated
`handlers.o` files are byte-for-byte identical. The handler-only core C text is
identical to baseline core C text. Handwritten root assembly text also matches.
Thus the controlled difference between the two PGO groups is the C compilation
(and profiling the runner's C source), rather than a different handler profile.

Core `quickjs.o` native text changes from **717,244 bytes** without C PGO to
**664,560 bytes** with C PGO (-7.35%). This is code size, not a speed measurement.
No global reservation of VM registers is imposed on C functions: normal C calls
continue to follow AAPCS64 and preserve their callee-saved registers. Native
handler audits still reject stack frames, protected-register writes and calls.

## Correctness

All **42 compiler/build-plan checks pass**, including full/handler-only flag
scope, mutually exclusive modes, absent instrumentation on assembly and the
C-only build plan. Instrumented qjsc can compile/link/run standalone hello;
profile-use qjsc also compiles/link/runs it without a profiling runtime.

Both measured PGO configurations pass 16,399 differential cases (checksum
`3225258874`), 9,101 raw-bytecode checks, 244 ownership checks, 34 interrupt
checks, 210 JS-call checks and ten upstream suites. The training executables
also pass these directed counts. The complete integration target still stops at
the known C-baseline `for await` close-order failure: expected
`next,close-start,close-end,after`, got `next,close-start,after`.
No full Test262, runtime unwinder or ELF runtime result is claimed.

## Performance

The experiment runs each of the three frozen executables three times serially,
rotating group order. All runs use the same bytecode corpus and benchmark
harness. No compilation or other test runs alongside the performance loop.
Scores, binary/input/source hashes and power/thermal state are retained.

| Group | Three scores | Median | CV |
| --- | --- | ---: | ---: |
| `baseline` | 7981, 7932, 7997 | 7981 | 0.42% |
| `handler_only` | 8038, 8005, 8073 | 8038 | 0.42% |
| `full_program` | 8412, 8459, 8439 | 8439 | 0.28% |

Using the ratios of three-round total-score medians:

- Handler-only PGO versus baseline: **+0.71%**.
- Whole-program PGO versus baseline: **+5.74%**.
- Whole-program PGO versus handler-only PGO: **+4.99%**.

The per-round whole-program gain versus baseline is approximately **+5.40%,
+6.64%, +5.53%**. Whole-program score CV is 0.28%, versus 0.42% for each control.
The improvement is repeatable in these local rounds and substantially larger
than the observed total-score variation. The two PGO builds have identical
handler objects, making the newly profiled C code the important added scope.

Component medians also differ. Whole-program versus baseline improves
EarleyBoyer **15.42%**, Crypto **14.30%**, PdfJS **13.31%**, Splay **11.64%**,
and CodeLoad **10.75%**. NavierStokes is unchanged; Richards is **-0.17%**.
Against handler-only PGO, whole-program zlib is **-0.97%** and MandreelLatency
**-0.50%**. Thus this is a total-score improvement, not an all-components win.
Every component's raw values, median, ratios and CV remain in `summary.json`.

Training and evaluation use the same Octane corpus. These results establish a
local benefit on that corpus, not a guaranteed 5–10% gain on held-out or general
application workloads. The entire run is on battery, with no reported thermal
warning; CPU frequency and core assignment are not pinned. Power/thermal state
is retained in the raw metadata. No LTO or new hand-authored likely weights
are involved in the improvement.


## Evidence

[Raw evidence](benchmarks/whole-program-pgo-20261109/README.md) includes profile
provenance, C counter sections, matching handler hashes, changed C text hashes,
actual test output and all per-run/per-suite measurements. Binaries, raw
profiles and complete object bundles stay in `.obj-handlerc-full-pgo-evidence`
and the separate object directories as local build products.
