# Final bytecode writer: remove post-emission remapping

Parent: `373d213`. Accepted IC performance baseline remains `68a1166`. This checkpoint repairs the major new CodeLoad cost; it does not claim completion or whole-suite acceptance of the IC port.

`quickjs-bytecode-writer.inc` owns final instruction output. Peephole rules and their compact integer/register helpers use the same writer for opcode bytes, typed operands and copied raw instructions. A small state records remaining operand bytes and whether the registry declares feedback. Completing an instruction appends its dense u32 slot index. Bytes that happen to look like opcodes inside an operand remain data. Labels, branch operands and source records use actual final positions while being generated.

The separate encoding pass, second bytecode buffer, per-byte PC map, relocation scan and label/source remapping are deleted. The existing final branch shortener still adjusts its own offsets. Initial branch relocations remain wide and safe; earlier short-branch selection is a possible further optimization, not silently restored with old operand-size assumptions. Initial output capacity uses parser bytecode length as an estimate; growth remains available. Reserve occurs after early metadata allocations, with explicit OOM propagation and output cleanup. Cache-hit handler code, VM registers, frames and ownership ABI are unchanged.

All 21 original Octane bytecode files produced by both modes are byte-identical to the frozen explicit-slot inputs. Version 6, fresh vector creation, atom ownership, serialization and ROM behavior remain the same. Actual handler archive members are byte-identical to the prior audited objects, which contain zero normal calls. All older frozen binaries retain their hashes.

## Correctness

C and both native modes pass 53,488 encoding checks over real compiler output. Added metamorphic checks re-emit real compiled instructions through chunks crossing operand boundaries, including opcode-looking and 0xff operand bytes. Controlled allocator failures check that later writes stop after an output allocation error. Existing long/short branches, catch/finally, `with`, source locations, endian conversion, format version and ROM checks remain in place. Both native ASan C-engine builds pass the same checks; support archives and generated machine code are not ASan-instrumented.

Existing feedback (129), named (242), prototype (582) and shared-megamorphic (577) checks pass in both native modes. C, plain and TOS each complete full pinned test262: 19/52,644 errors, 47 exclusions and 903 skips. Every error file is byte-identical to frozen pristine upstream; no exclusions or expected errors are added.

## Compiler work and isolated CodeLoad

Separate diagnostic clocks, run before uninstrumented timing, measure about 1044 ns per completed function in label resolution versus 1582 ns after the earlier allocation repair. The old extra encoding phase is gone: operand insertion is now part of about 511 ns of instruction emission. Do not interpret a zero separate encoding counter as free operand writes. Shortening still costs about 152 ns/function, versus 51 ns before the format change. Adaptive work counts differ, so clocks explain phase work rather than constitute acceptance scores.

Three serial rotating rounds of original **isolated CodeLoad**, without concurrent builds, profiles or correctness suites:

| Mode | Shared-cache control | Allocation repair | Final writer | Writer vs allocation repair | Writer vs shared-cache |
|---|---:|---:|---:|---:|---:|
| Plain | 42814.87 | 38569.88 | 42512.63 | +10.22% | −0.71% |
| TOS | 43008.33 | 38797.16 | 42692.12 | +10.04% | −0.74% |

These are geometric means; all samples remain retained. Every original check succeeds, with 21 bytecode files loaded and zero source files. The major added regression is recovered. The residual negative result is not declared to be noise or exact parity. No new whole-Octane score is inferred from this isolated result. Full IC acceptance still requires the runtime fixes and integrated batch described in PLAN.md.

Evidence: [evidence/bytecode-writer](evidence/bytecode-writer). Production and diagnostic images stay separate in `.obj-ic-writer`.
