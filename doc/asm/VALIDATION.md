# Historical Linux compile-only validation record

For the newer native Apple Silicon execution results, see
[DARWIN_VALIDATION.md](DARWIN_VALIDATION.md). This file preserves the original
patch author's cross-compilation evidence.


Base: `712e8c0ca26949477c38f91dbaf955cc48e2f261`, qscSeed/quickjs.
Host: x86_64 Debian 13. Target: little-endian AArch64 Linux ELF.

The latest instruction changed the scope to compilation only and authorized
obtaining a cross toolchain. **No target executable, test suite, performance
benchmark, Octane workload or BOLT operation was run for this revision.**
Executing the host-built `host-qjsc` for source generation is a build step,
not a target interpreter correctness test.

## Toolchain obtained

35 packages (53.2 MB download) were obtained from Debian's official trixie
archive using APT signed metadata and the Debian archive keyring, then extracted
inside the workspace. No system-wide installation or emulator was needed.

- GCC 14.2.0 (`14.2.0-19`), target `aarch64-linux-gnu`.
- Binutils 2.44.
- ARM64 glibc 2.41 development sysroot.
- Exact packages/hashes/provenance: `compile-validation/toolchain-*`.
- The local wrapper prefix was
  `/workspace/scratch/027ea8520468/cross-toolchain/bin/aarch64-linux-gnu-`.

## Passed: production compile and link

```sh
make -j4 OBJDIR=.obj-aarch64 CONFIG_ASM_AARCH64=y \
  CROSS_PREFIX=/workspace/scratch/027ea8520468/cross-toolchain/bin/aarch64-linux-gnu- \
  all .obj-aarch64/test_asm_raw .obj-aarch64/test_asm_interrupt \
  .obj-aarch64/quickjs-asm-aarch64.pic.o \
  .obj-aarch64/quickjs-asm-aarch64.debug.o \
  .obj-aarch64/quickjs-asm-aarch64.nolto.o \
  .obj-aarch64/quickjs-asm-aarch64.fuzz.o
```

Exit status 0. The final build log contains no compiler/linker warnings or
errors. This built/updated the production targets, then linked `qjs`, `qjsc`,
`run-test262`, `libquickjs.a` and the two test executables. The five executables
are ELF64 little-endian AArch64 PIE binaries with loader
`/lib/ld-linux-aarch64.so.1`. **The test executables were only compiled/linked.**
Normal, PIC, debug, non-LTO and fuzz ASM object rules were compiled. A complete
LTO build, complete fuzz build, sanitizer execution and test262 were not run.
The unused original C-only opcode helper functions are marked `__maybe_unused`.

Logs and hashes: `compile-validation/build.log`, `elf-audit.txt`,
`artifacts.json`. Existing compatible cross-compiled library objects were
reused by the final incremental build; source dependencies recompiled all
changed C and ASM and relinked outputs.

## Passed: static entry/dispatch verification

`tools/asm-coverage.py` checked the final production assembly object and C
object using `readelf` and AArch64 `objdump`:

- 250 runtime handler symbols at 250 distinct code addresses.
- 237 normally continuing handlers each have a private `BR x9` site.
- 13 terminal return/throw/tail-call/suspension handlers have no normal dispatch.
- 284 indirect dispatch sites total, including multiple fast/slow tails,
  interpreter entry and exception rebase.
- No `js_asm_step` relocation in the ASM object.
- No `js_asm_step` symbol in the production C object.
- Registry contains exactly the runtime opcode set, excluding 19 temporary
  compiler instructions. Six unused byte values trap.
- Object contains unwind/CFI information. This is not an unwinder runtime test.

The machine-readable `assembly-entries.json` deliberately reports no observed
execution counts. Distinct symbols alone are not proof of correct handlers.
The audit does not silently substitute C oracle case coverage.

## Additional compile checks

- The current default and `CONFIG_ASM_TRACE` assembly were independently
  assembled using the already available LLVM 19.1.7 library. Both produced
  AArch64 ELF relocatable objects. GNU cross assembly also passed.
- Both backend configuration flags together are rejected, as expected.
  See `mutual-exclusion.log`.
- The trace C/ASM variant was separately compiled and linked into an AArch64
  `qjs` using the same runtime library objects. See `trace-build.log`.
- Patch whitespace/application and source-package validation are recorded in
  the delivery package notes. These are file checks, not runtime tests.

## Not verified

No ARM64 execution, JS semantics acceptance, branch/exception behavior under
execution, register liveness across callbacks, ABI/refcount balance, dynamic
opcode coverage, sanitizer result, complete test262 or performance measurement
is established. Compilation can succeed despite semantic bugs. This backend
is experimental and should not be treated as production-ready.

C runtime services remain as detailed in `RUNTIME_BOUNDARY.md`, including
complex arithmetic/coercion, class and iterator operand-cell algorithms. The
claim is substantive assembly opcode handlers with assembly dispatch/PC and no
production C opcode interpreter, **not** that all runtime algorithms are native.

The earlier host/reference-test results are retained under `history/`. They
belong to the previous stub-based implementation and do not validate this
rewritten revision. No old sanitizer or host-test pass is presented as a
current ARM64 test result.
