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
