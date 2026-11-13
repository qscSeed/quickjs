# VM-owned entry frame (2026-11-13)

Stage 1: the C `JSAsmState` is an entry/exit transfer buffer. `js_asm_run`
allocates a 304-byte VM-owned root frame: the live 176-byte state prefix,
128-byte C ABI save area, and transfer-buffer address in the unused save-area
space. Child frames already start with the same state prefix. Copy-in/out is
once per C/VM entry, never per opcode or native JS call. Include the entry frame
in the C stack-limit guard.

The local V8 reference is `../chromium/src/v8/src/builtins/arm64/builtins-arm64.cc`:
`Generate_JSEntryVariant` (line 638) and `Generate_InterpreterEntryTrampoline`
(line 1296). Borrow explicit ownership and layout of entry/function frames.
Do not introduce a JS-function FP register. The existing x29 C unwind anchor
continues to identify the root C save area; generated handler FDE rules remain
CFA=x29+128, including while child/temporary frames are active.

This checkpoint deliberately keeps x27=state until the separate SP-relative
lowering change. No performance conclusion and no Octane run for this stage.

Validation: 133 compiler/layout/object tests; both modes 14,292 raw checks,
16,399 differential cases (checksum 3225258874), 210 native-call checks with zero
ordinary/base-constructor C fallbacks, ownership 421, interrupt/reentry 34,
and the existing frame/constructor/protocol/language smoke suites. ELF/Mach-O
and instrumented handler objects remain covered by compiler tests. Evidence is
stored alongside this file; isolated binaries remain in
`.obj-entry-frame/root-owned`.

`build.py` rebuilds quickjs.o at O2 and links it with the unchanged original
library objects and O3 handlers, with a C-source hash gate (PGO/LTO off).
