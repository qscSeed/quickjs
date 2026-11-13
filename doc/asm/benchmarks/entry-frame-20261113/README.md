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

## Stage 2: SP-relative state, x27 constant pool

The current contract assigns no state GPR or JS-function FP. Normal regions
use `llvm.read_register("sp")` plus ordinary GEP/load; poll continuations have
64 temporary bytes, protocol regions their typed work-area size, and child
initialization loads parent SP from child+256. Thin C bridges publish state
at the corresponding displacement, including atom/destructor 16-byte spills.
x27 is the constant pool, committed at root/child entry and parent return.
JS-to-JS calls still use the existing BL/RET path with no per-opcode C calls.

Machine evidence: get_var_ref0 starts with `ldr x8, [sp, #72]`; push_const8 uses
`add x8, x27, w8, uxtw #4` and no state->b->cpool pointer chain. x19 remains
unused by handlers; x29 retains the root C unwind role only.

Validation: 135 compiler/layout/object tests, both modes' full smoke cohort
above, all 250 ELF profile-generated handlers plus their root assembly, and
all 250 trace handlers plus root assembly. Negative object mutations reject
state stores/undeclared loads, SP writeback and SP/FP writes; the poll base
policy cannot be widened through manifest metadata. The audit tracks native
state-prefix access through aliases/CFG joins. This remains a compiler for
trusted handler algorithms, not a proof of arbitrary heap/range bounds.

A 3-round short diagnostic (`micro/`, 2M iterations) compares the previous x27
state artifacts with this SP-state candidate. No compiler or other test ran
concurrently. Checksums agree. Median call0 time is 24->27 ms plain and 23->25
ms cached; constructor is 98->97 / 94->93 ms. Missing-argument and constant
samples are also retained. The 14-98 ms samples have coarse timer resolution;
these are preliminary diagnostics, not overall scores. In particular do not
promote an overall performance baseline or infer recovered Octane performance.
The restored pool currently follows parent->b->cpool at return; that is a
candidate for the next narrowly scoped follow-up.
