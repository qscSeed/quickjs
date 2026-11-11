# Native continuation migration

Stage 1 moves property-get slow-path result/error handling, receiver destruction,
and ordinary call result checking and ordered operand-range cleanup into typed
SSA programs (`tools/asmgen/native_ir.py`). Both interpreter modes share those
programs. Fixed C services remain jump boundaries; no new C helper calls are
introduced. All six ordinary call opcodes retain separate generated BR sites.

Native continuations declare scalar lanes, readable VM registers, service
signatures and ownership roles. Their memory/owner operations use the existing
SSA verifier and native object audit. Ownership roles describe the algorithm;
they are not a full linear proof for arbitrary native memory ranges.

Validation: 118 compiler/native-object tests; both modes pass 14,292 raw checks,
16,399 differential cases (checksum 3225258874), 210 call checks, 2,855 native
base-constructor entries, with zero ordinary-bytecode/base-constructor C
fallbacks. Top-cache, bindings, numeric and protocol smoke tests pass. C/GC
sources unchanged, handler O3, C O2, PGO/LTO off. Frozen build and proof:
`.obj-native-ir/batch1`. Performance gate follows the larger frame migration.

Stage 2 moves prepared-constructor result selection/abandonment, constructor
operand cleanup, capture-close selection and child argument/local release into
IR. The child release loop reads tags first and preserves left-to-right order.
Parent restoration is a canonical fixed-register/SP/RET terminal, separately
reported as `native_frame_return_sites`, not an ordinary handler return.
Frozen smoke build: `.obj-native-ir/batch2`. Both modes pass the stage-1 checks;
ownership and interrupt/reentry suites additionally exercise destructor
clobbering, closure close ordering, nested reentry and stack limits. Native
constructor entry itself is the next stage.

Stage 3 replaces JS_FRAME_ENTER with shared typed frame-entry programs:
function-kind guards, interrupt ticks and poll results, aligned stack sizing and
limit checks, argument copy/retain, missing-argument and local initialization,
reference-slot clearing and runtime-frame publication are LLVM IR. The remaining
entry assembly only saves/reloads cold C argument lanes, switches native SP,
commits the fixed register bank, dispatches and returns at declared ABI exits.
Native terminal role/template checks separately audit these SP/RET permissions.
Additional native layout fields live in contract.json and are checked against C
`offsetof`. ELF profiling instrumentation still compiles/audits these programs.

Validation: 120 compiler/native tests; both-mode standard smoke plus ownership
265, interrupt/reentry/stack-limit 34, comparisons 3153, truthiness 122, indexed
149, constructors 40 and language/closure/loop/bigint/builtin tests pass. The
builtin test requires qjs --std. Frozen non-PGO build: `.obj-native-ir/batch3-final`.
