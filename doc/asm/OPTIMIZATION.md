# ARM64 optimization stages

Initial checkpoint: `722b69f`. All stages preserve the bytecode format and
use the same 21 offline Octane files and pristine Bellard C baseline.

## Stage 1: original property and dense-array fast paths

Assembly now performs shape-hash lookup and ordinary prototype traversal for
`get_field`, `get_field2` and `get_length`, and direct own-data-property stores
for `put_field`. Accessors, exotic objects and other misses use the existing
C runtime. Dense-array integer reads and existing-element stores are native,
as is in-capacity append with the original extensibility/prototype/length
guards. Reference-counted releases still enter C in this stage.

Private offsets have C static assertions; a startup constructor validates
bitfield encodings independently of NDEBUG (the successful checks fold away).

Validation: 57 new guard/ownership checks agree with pristine C; 10 upstream
suites, 161 raw checks and 34 interrupt/reentry checks pass. ASan/UBSan reports
no diagnostics, with leak detection disabled. The existing async-close
integration failure remains identical to the pristine C baseline. Object
auditing passes and the source still cross-assembles for AArch64 Linux ELF.

One complete paired Octane run passes: pristine C 7310, stage-1 ASM 6460
(ASM/C 0.884x). The initial five-round ratio was 0.847x. This single pair is
only a directional checkpoint, not a stable performance claim; final changes
will receive a multi-round comparison. Compact evidence is in
[benchmarks/optimization-stage1](benchmarks/optimization-stage1/comparison.md).

## Stage 2: native reference releases and closure slots

All assembly release sites now inline the tag check and reference-count
decrement, calling `js_asm_destroy_value` only after the count reaches zero.
That stub invokes `__JS_FreeValue` without decrementing a second time. Argument
ranges are released in a native left-to-right loop; cursor/count are saved only
when an actual destructor is called. Simple closure-slot lookups use checked
state/JSVarRef offsets and cover both attached and detached references. The
old free-value/free-range/closure-slot helper calls are absent from the object.

Added 169 C-level ownership checks: replacement is published before finalizing
the old value; alias assignment and getter results retain ownership; 48
argument destructors run once; attached/detached closures and TDZ work. C and
ASM agree. Finalizers only inspect C memory and never execute JavaScript.
The 57 guard checks, upstream/raw/interrupt suites and ASan/UBSan runs pass;
object audit and Linux cross-assembly pass. The known baseline async-close
failure is unchanged.

One complete paired bytecode run passes: C 7394, ASM 6555 (0.887x). This remains
a directional single-pair checkpoint. Removing C calls alone has not erased
the performance gap; the next stage addresses redundant memory traffic and
instruction selection. Evidence: [stage 2](benchmarks/optimization-stage2/comparison.md).

## Stage 3: addressing, synchronization and cold-only spills

Fixed local/argument slots use direct offsets; closure loads no longer copy a
helper-style return register. Releases publish PC/SP only before actual C
destruction. Property/iterator getter results remain in x0/x1 through ordinary
releases and spill only when destruction needs C. Dispatch uses absolute
handler pointers, matching the original C VM's load-opcode/load-target/branch
sequence; loader-relocated data resides in Mach-O DATA_CONST / ELF data.rel.ro.

The upstream/57 guard/161 raw/34 interrupt suites pass. Ownership checks were
extended to 174, including a dense-array getter whose temporary receiver is
destroyed while the returned object must remain live, and a missing-property
undefined result. The C control and ASM sanitizer builds agree. ASan/UBSan
reports no diagnostics; object auditing and Linux cross-assembly pass.

A final multi-round experiment will compare this checkpoint with pristine C
and separately evaluate an opt-in one-value stack-cache prototype. Stage-1/2
single-pair results are not used to select cache behavior.
