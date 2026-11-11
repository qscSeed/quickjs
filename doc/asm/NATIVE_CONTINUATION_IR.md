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
