# Primitive TypedArray stores in shared IR

Parent d0af2dd. This ports the retained mainline numeric-store optimization
into the typed compiler, using the same graph for ordinary and cached entry.
Handlers O3, C O2, no PGO/LTO, compact-call inlining off. This is a correctness
checkpoint; a complete non-PGO performance comparison follows this batch.

The existing dense-array path now routes other classes to a guarded typed
store. Int32 inputs support Uint8Clamped/Int8/Uint8/Int16/Uint16/Int32/Uint32;
int32 or double inputs support Float32/Float64. Clamp, integer truncation,
signed integer-to-double conversion and double-to-float truncation are typed
operations visible to LLVM. Raw Float64 data remains unchanged, including
NaN payload and signed-zero bits. No fast-math flags are introduced.

Object and integer-key guards precede class/length accesses. Exact supported
class and unsigned bounds guards precede the data-pointer dereference. Failed
guards do not change PC, owners, stack or receiver contents. Float16/BigInt,
non-int keys, detached or out-of-bounds views, and coercing inputs use the
original C setter, retaining its conversion order and exceptions.

`typed_store` explicitly commits the consumed primitive value/integer key;
`typed_complete` releases the receiver through the existing completion ABI.
Raw storage has no previous JSValue owner. The verifier checks the exact
class/unsigned-bounds **edges**, destination receiver/index/width, scalar
type, primitive facts and live owner set. It rejects a false edge joining the
nominal success block, skipped stores and reuse of consumed operands.

Validation:

- 157 compiler/type/ownership/layout/object tests pass. Real ELF and Mach-O
  objects in both modes are checked with profile instrumentation, all nine
  supported classes and zero normal BL calls.
- Both modes pass 40,376 assertions against the original C setter, including
  exact whole-buffer bytes, nonzero view offsets, all numeric class/key/value
  combinations, signaling/quiet signed NaN payloads, signed zero, integer
  truncation/clamp, unsupported values/classes, detaching coercion, OOB Symbol
  exceptions, assignment results, Proxy receivers, realms and interrupt budget.
- The identical fixture passes against frozen pre-store handlers with the
  expected C fallbacks, and with the new handlers plus C-core ASan/UBSan.
  Leak detection is disabled; generated assembly memory is not instrumented.
- Raw bytecode 14,292 checks/mode; calls 210 (zero ordinary/base constructor C
  fallbacks); differential 16,399/checksum 3225258874; ownership 421;
  interrupt/reentry 34; prototype 61; numeric 82; indexed 149; top-cache 1,738;
  cached properties/protocol/frame/fast-path and language/closure/loop pass.

`checks.json` and `extra-checks.json` retain commands and outputs. The original
mainline fixture was adapted only to use a test-local EXPECT_FAST_TYPED_STORE
counter expectation (the engine has no matching feature flag). `proof.json`
pins source/binary hashes; full manifests and store-handler disassembly are
retained. Reproduction uses the preceding frozen stage-1 support library and
pre-store combined prototype/double-pair library, as recorded in the scripts.
Known pre-existing integration failures are not claimed fixed.
