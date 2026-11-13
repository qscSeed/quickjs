# Mainline prototype and cached double-pair IR port

Parent c318163; mainline b795a39 (optimizations c03dec8/442c5c5). Handlers O3,
C O2, PGO/LTO off, compact-call inlining off. This checkpoint validates the
implementation; the full non-PGO performance gate follows the remaining IR
batch. No speedup is claimed here.

The same typed property-read graph now follows the executing realm's String
prototype for non-index primitive properties, and actual fast-array prototype
chains on named misses. Integer atoms, unsupported primitives, slow arrays,
Proxy/accessor/lazy descriptors and budget exhaustion retain the C service.
The original receiver survives getters. Borrowed results are retained before
receiver release, with explicit receiver/realm lifetime roots.

One declared readonly bank permits the load of JSContext.class_proto through
x28. Layout assertions validate the C offset and String class number. Actual
object mutations verify that writes, adjacent context fields, widened bank
permissions and unrelated snapshot declarations are rejected. No register is
added; the actual object uses ldr [x28,#88]. Mach-O/ELF, both modes and profile
instrumentation are covered by the compiler tests.

Mainline's float-pair path is a shortcut for two doubles in cached add/mul,
not a paired-memory-load change. The shared numeric builder selects this
storage-ABI branch only in those two cached handlers. Integer overflow and
negative zero retain their old mixed-number path. The actual emitted direct
path loads the left FP payload and moves the cached right payload to an FP
register, then FADD/FMUL; it does not run integer conversion. No fast-math
flags or per-bytecode calls are introduced.

Validation:

- 150 compiler/type/ownership/object/layout checks pass.
- Combined prototype+double-pair binaries pass raw bytecode 14,292 checks per
  mode; native calls 210 with zero ordinary/base-constructor C fallbacks;
  differential 16,399 cases, checksum 3225258874; ownership 421; interrupt 34;
  cached properties 78; top-cache 1,738; protocols 64; compact-call semantics
  3,808; frame fallback 1,792; fast paths 57; upstream language/closure/loop.
- New property fixture passes 61 checks per mode: direct methods, strict
  getter receivers, lazy/Proxy/slow-array/index fallbacks, budget, custom/null
  String prototypes and cross-realm execution. Against the frozen pre-port
  handlers, the same values pass with the expected C fallback counters.
- The prototype-only checkpoint additionally passes the same fixture with
  C-core ASan/UBSan (leak checks disabled); generated machine code itself is
  not instrumented. Combined numeric boundary/coercion checks pass 82 per mode,
  covering doubles, mixed operands, infinities/NaNs, signed zero, integer
  overflow, string/BigInt coercion and evaluation order.

`checks.json`, `extra-checks.json`, `numeric-checks.json` and `compiler.log`
retain exact commands/results; `proof.json` records source/binary hashes and
selected function provenance. Compressed manifests retain full object audits.
The build scripts preserve the original local frozen-library paths; recreate
the preceding stage-1 artifact first if rerunning them. The extra sanitizer
control uses prototype-only artifacts as its recorded commands show.
