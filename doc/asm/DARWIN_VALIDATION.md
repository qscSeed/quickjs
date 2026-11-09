# Native Apple Silicon validation — 2026-11-08

The ARM64 backend builds and executes natively on Darwin arm64 using Apple
Clang 21.0.0. This is the production assembly interpreter, not the host C oracle.
Machine-readable results: [darwin-runtime-results.json](darwin-runtime-results.json).
A later [Octane bytecode comparison](OCTANE_BYTECODE.md) measures performance;
this document preserves the initial functional-validation scope.

## Applied source and fixes

The supplied `quickjs-arm64-diff/quickjs-arm64.patch` targets qscSeed commit
`712e8c0ca26949477c38f91dbaf955cc48e2f261`. It was adapted to this clean
checkout at `7d1c13c5d8f8c6b32893786ed35cdcebd88194d2`; the checkout was not
upgraded to the patch's upstream base. Patch SHA-256:
`16cbb83a6ea680a20d4ae1532ba76e5de2b2d2762e4badfae0166f64e230daa7`.

- Kept the checkout's Test262 revision and existing 16-byte value layout.
  Added `JS_GetInterpreterBackend()` without the newer NaN-boxing header hunk.
- Moved the differing negative value tags into `quickjs-asm.h` constants with
  matching C static assertions. String, symbol, bigint and rope checks now
  match this checkout.
- Added Mach-O sections, C-symbol prefixes, PAGE/PAGEOFF relocations and
  private alternate handler entries. `L` local labels keep CFI in one region.
  The register ABI and 128-byte entry frame remain as documented in README.
- Replaced multi-statement CPP expansions with assembler macros: semicolons
  start comments in Apple's ARM64 assembler. Otherwise all opcode constants
  collapse to zero and atom constants to one, even though some smoke tests run.
  The object audit now verifies every opcode and atom number on Mach-O.
- Fixed `call_constructor`: the stack contains constructor, new.target, then
  arguments. The supplied handler reversed constructor and new.target, causing
  explicit `super()` calls to invoke the wrong constructor and initialize
  derived private fields twice. The class integration test exercises this.
- Extended `tools/asm-coverage.py` to audit Mach-O objects and LLVM disassembly.
  The assembly source also still cross-assembles for AArch64 Linux ELF; Linux
  execution was not performed in this session.

## Build and run

From the `quickjs` directory, use sequential configurations because executable
names and the configuration stamp are shared:

```sh
make -j6 OBJDIR=.obj-arm64 CONFIG_ASM_AARCH64=y all \
  .obj-arm64/test_asm_raw .obj-arm64/test_asm_interrupt
./qjs -e 'console.log((2 + 3) * 7)'
TZ=UTC make OBJDIR=.obj-arm64 CONFIG_ASM_AARCH64=y test
.obj-arm64/test_asm_raw
.obj-arm64/test_asm_interrupt
./qjs tests/test_asm_interpreter.js
```

The last command currently fails in `test_for_await`; do not treat it as a
passing full integration suite. `make test-asm` consequently fails there too.
The other commands pass. Without `CONFIG_ASM_AARCH64=y`, the default remains C.

## Execution results

| Check | Result |
| --- | --- |
| Upstream suites: closure, language, builtin, loop, bigint, cyclic import, worker, std, rw handler, Intl | 10/10 pass with `TZ=UTC` |
| Raw bytecode, branches, invalid opcodes and value protocol | 161 checks pass |
| Interrupts, context reuse, native reentry and stack limits | 34 checks pass |
| Added integration suite | First 14 tests pass; test 15 fails at async iterator close |
| ASan + UBSan | Same results; no sanitizer diagnostics; leak detection disabled |
| Actual traced valid opcodes | 213/249, with 36 not observed |
| Object audit | 250 distinct entries; 237 normal handlers have private dispatch; 284 dispatch sites total; no C opcode oracle |

Intl date expectations require `TZ=UTC`; the C interpreter has the same
timezone dependency. This is a process-local test setting.

The integration failure expects `next,close-start,close-end,after` but obtains
`next,close-start,after`. It reproduces in the default C backend and in a fresh
build of pristine `git archive HEAD` source, so it is a baseline semantic issue.
It has not been suppressed or repaired as part of applying this backend.

Sanitizers instrument C runtime code, not handwritten assembly memory accesses.
Partial opcode coverage does not establish correctness of unobserved handlers
or all paths in observed handlers. Full Test262, native unwinder validation,
Linux execution and performance benchmarks were not run.

## Coverage reproduction and local evidence

```sh
make -j6 OBJDIR=.obj-arm64-trace CONFIG_ASM_AARCH64=y CONFIG_ASM_TRACE=y \
  qjs .obj-arm64-trace/test_asm_raw .obj-arm64-trace/test_asm_interrupt
# Set an absolute trace path, then run the suites above with the trace build:
QJS_ASM_TRACE_FILE="$PWD/.obj-arm64-trace/opcodes.trace" ./qjs tests/test_language.js
python3 tools/asm-coverage.py --generated-dir .obj-arm64-trace/generated \
  --object .obj-arm64-trace/quickjs-asm-aarch64.o \
  --native-object .obj-arm64-trace/quickjs.o \
  --objdump "$(xcrun --find llvm-objdump)" \
  --trace .obj-arm64-trace/opcodes.trace --json
```

A single suite will not reproduce the combined coverage count. Combined traces,
per-suite logs and the full audit are in `.obj-arm64-trace/runtime-validation/`.
The C comparison/pristine-baseline logs are in `.obj-arm64/runtime-validation/`;
sanitizer logs are in `.obj-arm64-sanitize/runtime-validation/`.
These ignored build directories are local evidence, not source artifacts.
