# Follow-up after the running compact-feedback cohort

Do not modify production sources or build while `.obj-ic-compact/scored.py` is
running. This is a local static compiler experiment, not a product change or
performance claim. Current full-suite binaries do NOT contain this change.

`decode.ll` compares the existing i32 inline-asm LDR-W output followed by zext
against an i64 output, `!range !{i64 0, i64 4294967296}`, trunc and zext. The
actual AArch64 instruction writes W and therefore defines the entire X output
with zero upper bits. This is an instruction fact, not a feedback-index bound
assumption. Local clang -O3 emits LDR+MOV+RET for the old form and LDR+RET for the
range form. Preserve the assembly. The current real cached get_field prefix has
a redundant MOV Windex,Windex before scaled addressing; check actual generated
objects before claiming that it is removed too.

Possible next stage: keep Typed IR decode results i32 and all guards unchanged;
only teach backend feedback_index and simple decode_atom to lower LDR-W through
an i64 result carrying the true 32-bit range, then truncate. Module.md can emit
range metadata alongside debug locations. Verify uint32 boundary atoms/indices,
ROM and PC advance, all native audits, both ABIs, fresh PGO, exact upstream
failures and measured dynamic work. The tuple atom+PC asm output cannot carry
an integer range on its struct result; leave it alone initially. Do not apply
range facts to arbitrary read_register or unknown asm outputs.

Do NOT drop runtime feedback bounds checks merely because preparation validates
all dense operands. Source audit found bytecode writes only at construction and
read-time atom fixup; the writer copies before patching atoms. But the current
JS_ReadFunctionBytecode scans formats and fixes atoms; it does NOT establish
all jump targets are instruction boundaries. A malformed branch into an operand
could decode a noncanonical feedback index even with a prepared vector. A safe
static-bound replacement would require an explicit control-flow/canonical-PC
proof and corresponding negative tests, or stronger loader/preparation validation.
Keep existing nonzero/liveness/bounds/class/key/owner guards in this stage.

Other architectural direction, NOT implemented: V8 map identity implies the
instance type; QuickJS currently shares shapes across classes and therefore
must load/check object.class on every IC hit. A class-bearing shape identity
would require class-sensitive shape interning/initial IDs, cloning/mutation and
exhaustion invariants, plus rejection of a handler whose class disagrees with
its encoded map. Do not simply remove the existing class guard, or disable
caching custom/cross-class objects: the own-class fixture proves actual hits
for those objects. Evaluate only after the current cohort and simpler safe
known-width decoder work, with its own staged baseline and complete tests.
