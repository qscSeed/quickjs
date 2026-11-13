# VM-owned entry frame (2026-11-13)

Stage 1: the C `JSAsmState` is an entry/exit transfer buffer. `js_asm_run`
allocates a 304-byte VM-owned root frame: the live 176-byte state prefix,
128-byte C ABI save area, and transfer-buffer address in the unused save-area
space. Child frames already start with the same state prefix. Copy-in/out is
once per C/VM entry, never per opcode or native JS call. Include the entry frame
in the C stack-limit guard.

The local V8 reference is `../../chromium/src/v8/src/builtins/arm64/builtins-arm64.cc` (relative to the
QuickJS worktree):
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

## Stage 3: borrowed caller pool in existing child-header padding

Use the unused word at child+248 to save x27 before switching to the callee.
Return loads that pointer directly instead of following parent->b->cpool.
The pointer is borrowed: the parent function/frame already owns the bytecode
and its pool, and the GC does not move it. No JSValue owner or new allocation
is introduced. State remains 176 bytes, child header 272, root 304. C assertions
check that the field fits between the 72-byte JSStackFrame and saved parent SP.
The C core text is identical to stage 2 in both modes (`C-text-identity.json`).

| Child region | Offset | Bytes |
| --- | ---: | ---: |
| State prefix, including scratch | 0 | 176 |
| JSStackFrame | 176 | 72 |
| Borrowed caller constant-pool pointer | 248 | 8 |
| Parent native SP | 256 | 8 |
| Native result continuation | 264 | 8 |
| Copied args, locals, operand/capture area | 272 | Variable |

All 135 compiler/object tests and both modes' smoke/ownership/reentry cohorts
pass again. The canonical allocation audit now verifies the pool save too.
The state base rules, dispatch and BL/RET protocol are unchanged.

The longer diagnostic is `long-micro/`: 50M iterations, three serial rotated
rounds, all samples retained. PGO/LTO off, C O2, handlers O3; no concurrent
compiler or correctness jobs. The script and JS input are
`../register-state-20261112/call-micro.py` / `micro.js`. `old` is the preceding
x27-state artifact, `sp` is stage 2, and `pool` is stage 3. Times are milliseconds,
lower is better, medians of complete process-independent fixed-work runs.

| Case / mode | old | sp | pool |
| --- | ---: | ---: | ---: |
| call0 plain | 618 | 652 | 621 |
| call0 cached | 563 | 653 | 594 |
| missing args plain | 817 | 916 | 829 |
| missing args cached | 877 | 1070 | 853 |
| constant plain | 406 | 401 | 403 |
| constant cached | 358 | 355 | 354 |

Saving the caller pool improves these call diagnostics relative to stage 2.
Versus the prior x27-state version, plain call0 is +0.49% time and cached call0
is still +5.51%; that cached residual is not repaired/accepted as a performance
baseline. Missing-argument samples vary substantially (e.g. old cached
807/877/925 ms), limiting precision there. Process CPU medians are also retained
and show the same call0 direction. These are local call/constant diagnostics,
not Octane scores or isolated proof of a single instruction's cost. Complete
non-PGO Octane is deferred to the next batch; no overall baseline is advanced.


## Complete Octane follow-up

The [same-batch full non-PGO comparison](octane/README.md) is now complete:
12 valid runs, three rounds per mode/version. Plain median 7566->7706 (+1.85%),
cached 8377->8317 (-0.72%). The plain baseline is noisy (CV 4.19%), and cached
is lower in all three paired rounds. No stable overall improvement is claimed
and no performance baseline is promoted. All metrics/samples remain in totals.
