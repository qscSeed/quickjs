# Captured integer conditional composition in IR

Parent 779e21a. Adapt mainline c03dec8's cached get_var_ref; lte; if_false8
optimization to the current SP-relative state/LLVM ABI. Six entries participate:
get_var_ref, get_var_ref0..3 and get_var_ref_check. There is no new bytecode.
Normal entry still uses the original shared producer; only cached entry probes
the guarded composition. Handlers O3, C O2, PGO/LTO and compact-call inlining off.

The composite stack effect is derived from the original opcode descriptions:
push the captured value, compare two inputs, consume the boolean. This requires
one existing stack owner and produces none. The comparison uses the existing
integer LTE predicate. The compiler checks dependent opcode sizes/effects
against quickjs-opcode.h even for a partial compilation, and generated root
assembly checks the two opcode numbers against the assembler's own enumeration.

Cached non-int input, nonmatching opcodes and non-int captured slots go to a
named continuation of the unchanged producer, preserving the original PC,
payload/tag and owner. Checked access retains its original TDZ service. The hit
borrows a captured integer without retaining/pushing an intermediate owner,
performs signed i32 LTE, consumes the cached int, and uses the existing branch
counter/poll/dispatch boundary. Forward/backward target offsets remain relative
to the original if_false8 operand. Polling stays once per bytecode branch;
neither a per-bytecode C call nor a new reserved register/frame is introduced.

Bytecode reads use a narrowly declared readonly x20 capability: 3 bytes for
fixed-index entries and 5 for u16-index entries. Reads follow the original VM's
trusted-bytecode contract, not a new parser for arbitrary/truncated bytecode:
the producer's next opcode is readable; a matched LTE permits the next opcode;
a matched if_false8 permits its operand. Positive guard **edges** must dominate
each successive read. The emitted code retains those conditional loads; real
guard-page tests check that misses do not read past a final RETURN. Ordinary
memory loads, classification and integer comparison remain LLVM IR.

## Checked evidence

- 163 compiler/type/ownership/ABI/layout/object checks pass. Real Mach-O and ELF
  profile-instrumented compositions have zero normal BL calls. Mutating actual
  bytecode loads into stores or out-of-window reads, and widening permissions,
  is rejected. A malformed dependent LTE stack effect is rejected against the
  actual runtime registry. Root CFI and all 250 ordinary opcode symbols remain
  covered; only cached builds gain six named producer continuations.
- Both native modes pass 25,136 raw checks. The added matrix covers all six
  entries, signed int boundaries, both outcomes, forward/backward targets,
  expired/nonexpired budgets, first/second opcode misses and owned stack
  prefixes. Protected pages immediately after RETURN verify both lookahead
  miss boundaries under actual AArch64 execution.
- A dedicated private native fixture finds the exact three-opcode sequence in
  a compiled JS closure. A native callback arms its next branch counter to one.
  Both outcomes interrupt once, bypass catch/finally, restore current_stack_frame
  and leave the context reusable. Its 93 checks pass against pre-fusion, fused
  release and fused C-core ASan/UBSan in both modes. Leak detection is disabled;
  generated machine memory itself is not sanitizer-instrumented.
- The mainline captured-cache/comparison/branch JS fixture passes 101 checks
  per mode, including attached/detached captures, TDZ, mixed types, coercion
  order, integer overflow and mutable captured loop bounds.
- Existing checks pass per mode: TypedArray store oracle 40,376; prototype 61;
  native calls 210 (zero ordinary/base constructor C fallbacks); differential
  16,399/checksum 3225258874; ownership 421; interrupt 34; numeric 82; indexed
  149; cached properties/top-cache/protocol/call/frame/fast paths and upstream
  language/closure/loop.

Plain handler executable sections and symbol addresses match the repaired
predecessor. The final stack-description refactor also matches both verified
sanitizer targets in executable sections, runtime symbols and relocations for
handlers, core and root assembly; only a debug-section assembler symbol differs.
These identity records are retained separately. The sanitizer command targets
the earlier verified library as its exact commands show; byte identity connects
it to the final release build. The extra script includes the release commands
which were originally run after the sanitizer control.

Hashes, full compressed manifests, exact commands/results and entry disassembly
are retained here. Scripts depend on the recorded local frozen support paths.
This is the correctness checkpoint before accumulated non-PGO acceptance, not
a claim of an overall speedup. The earlier known integration failures remain
outside this change and are not claimed fixed.
